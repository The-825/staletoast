"""Check that sentences quoted in a paper score really are in the paper.

Each quote in docs/staletoast-paper-scores gets one of three answers:

    found           every part of the quote is in the paper, in order
    not found       the paper was read and the quote isn't in it
    couldn't open   the paper couldn't be read, so nothing was checked

Only "found" passes. It proves the words are there, not that they settle anything.

    python site/quote_check.py                       every score file
    python site/quote_check.py C-001                 one score file
    python site/quote_check.py C-001 --text copy.txt against a saved copy of the exact version

arXiv papers are fetched from arxiv.org at the exact version. The web version is tried
first, then the PDF when the pdftotext program is installed. Any other source needs
--text. Python 3.9+, standard library only. It is not part of CI, which has no network
step for this, so run it before opening a score pull request.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

import source_rubric

FOUND, NOT_FOUND, UNOPENED = "found", "not found", "couldn't open"
SCORES = source_rubric.DOCS / source_rubric.FOLDER
ARXIV = re.compile(r"https://arxiv\.org/(?:abs|pdf|html)/((?:\d{4}\.\d{4,5}|[a-z-]+(?:\.[A-Z]{2})?/\d{7})v\d+)")
MIN_WORDS = 4
MIN_PAPER_WORDS = 1000
MAX_BYTES = 60_000_000


class _Text(HTMLParser):
    SKIP = {"script", "style", "annotation", "annotation-xml", "head"}

    def __init__(self):
        super().__init__()
        self.parts, self.skipping = [], []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skipping.append(tag)

    def handle_endtag(self, tag):
        if self.skipping and self.skipping[-1] == tag:
            self.skipping.pop()

    def handle_data(self, data):
        if not self.skipping:
            self.parts.append(data)


def html_text(page):
    parser = _Text()
    parser.feed(page)
    parser.close()
    return "".join(parser.parts)

KEPT = "\u00ac\u00b7%<>=+^~\u2264\u2265\u2260\u00b1\u2248\u00d7"


def squash(text):
    """Drop spacing, hyphens and quote marks so layout can't cause a miss.

    Decimal points, minus signs, exponent signs and comparison signs stay, because
    0.23 for -0.23, 1e-3 for 1e+3 or p < 0.05 for p > 0.05 is a wrong quote.
    Returns the squashed text and the places in it where something was dropped,
    which are the only places a word can start or end.
    """
    text = re.sub(r"[\u2010-\u2015\u2212]", "-", unicodedata.normalize("NFKC", text)).casefold()
    text = re.sub(r"(?:^|(?<=[\s(\[=<>,^\u2264\u2265\u2260\u00b1\u2248~])|(?<=\de))-\s?(?=\d|\.\d)", "\u00ac", text)
    text = re.sub(r"(?<=\d)\.(?=\d)", "\u00b7", text)
    kept, edges = [], {0}
    for ch in text:
        if ch.isalnum() or ch in KEPT:
            kept.append(ch)
        else:
            edges.add(len(kept))
    edges.add(len(kept))
    return "".join(kept), edges


def _find(paper, edges, part, start):
    """Where part sits in paper as whole words, at or after start. -1 when it doesn't."""
    at = paper.find(part, start)
    while at >= 0 and not (at in edges and at + len(part) in edges):
        at = paper.find(part, at + 1)
    return at


def look_up(quote, texts):
    """found or not found. An ellipsis splits a quote, and its parts must appear in order."""
    parts = [part for part in re.split(r"\s*(?:\[\s*(?:\.{3}|…)\s*\]|\.{3,}|…)\s*", quote) if squash(part)[0]]
    if not parts:
        raise ValueError("a quote has no words in it")
    if any(len(part.split()) < MIN_WORDS for part in parts):
        raise ValueError(f"each part of a quote needs at least {MIN_WORDS} words, or it could match anywhere: {quote!r}")
    wanted = [squash(part)[0] for part in parts]
    for text in texts:
        (paper, edges), start = squash(text), 0
        for part in wanted:
            at = _find(paper, edges, part, start)
            if at < 0:
                break
            start = at + len(part)
        else:
            return FOUND
    return NOT_FOUND


def _get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "staletoast-quote-check"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise OSError(f"{url} is too large to read")
    return body


def _pdf_text(body):
    program = shutil.which("pdftotext")
    if program is None:
        raise OSError("the pdftotext program isn't installed")
    done = subprocess.run([program, "-", "-"], input=body, capture_output=True, timeout=120)
    if done.returncode:
        raise OSError("pdftotext couldn't read the PDF")
    return done.stdout.decode("utf-8", "replace")


def read_arxiv(source, get=_get, pdf_text=_pdf_text):
    """Yield each readable copy of the paper, and a note for each one that wasn't."""
    match = ARXIV.fullmatch(source)
    if match is None:
        yield None, "not an exact arXiv version, so it needs --text with a saved copy"
        return
    for kind, convert in (("html", lambda body: html_text(body.decode("utf-8", "replace"))), ("pdf", pdf_text)):
        try:
            text = convert(get(f"https://arxiv.org/{kind}/{match[1]}"))
        except (OSError, subprocess.SubprocessError) as error:
            yield None, f"{kind}: {error}"
            continue
        if len(text.split()) < MIN_PAPER_WORDS:
            yield None, f"{kind}: too short to be the whole paper"
        else:
            yield text, kind


def quotes(card):
    """(where, quote) for every sentence the score file says is in the paper."""
    people = [(f"scorer {number}", scorer) for number, scorer in enumerate(card["scorers"], 1)]
    if card.get("third"):
        people.append(("third rating", card["third"]))
    listed = [(f"{who} claims too much", scorer["claims_too_much"]["quote"]) for who, scorer in people if scorer["claims_too_much"]["answer"]]
    return listed + [(f"{name} settled", item["quote"]) for name, item in card["settled"].items() if item["by"] == "proof"]


def check(card, copies):
    """(where, quote, answer, note) for each quote. copies yields (text or None, note)."""
    wanted = quotes(card)
    if not wanted:
        return []
    texts, notes, copies = [], [], iter(copies)
    answers = {}
    while len(answers) < len(wanted):
        try:
            text, note = next(copies)
        except StopIteration:
            break
        if text is None:
            notes.append(note)
            continue
        texts.append(text)
        for index, (_, quote) in enumerate(wanted):
            if index not in answers and look_up(quote, [text]) == FOUND:
                answers[index] = FOUND
    missed = NOT_FOUND if texts else UNOPENED
    return [(where, quote, answers.get(index, missed), "" if index in answers else "; ".join(notes))
            for index, (where, quote) in enumerate(wanted)]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check that quoted sentences are in the papers they come from.")
    parser.add_argument("ids", nargs="*", help="record IDs to check; every score file when left out")
    parser.add_argument("--text", type=Path, help="a saved text copy of the exact version, for one paper")
    args = parser.parse_args(argv)
    if args.text and len(args.ids) != 1:
        parser.error("--text needs exactly one record ID")
    paths = [SCORES / f"{name}.json" for name in args.ids] or sorted(SCORES.glob("*.json"))
    counts = {FOUND: 0, NOT_FOUND: 0, UNOPENED: 0}
    for path in paths:
        card = json.loads(path.read_text(encoding="utf-8"))
        source_rubric.assess(card)
        copies = [(args.text.read_text(encoding="utf-8"), "saved copy")] if args.text else read_arxiv(card["source"])
        for where, quote, answer, note in check(card, copies):
            counts[answer] += 1
            print(f"{answer}: {card['id']} {where}: \"{quote}\"" + (f" ({note})" if note else ""))
    print(", ".join(f"{count} {answer}" for answer, count in counts.items()) + f", in {len(paths)} score files")
    return 1 if counts[NOT_FOUND] or counts[UNOPENED] else 0


if __name__ == "__main__":
    raise SystemExit(main())
