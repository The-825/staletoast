"""Paper scores on the source rubric (source-rubric-v4).

Two scorers from different model families rate a paper without seeing each other's
answer. Gaps are settled by quoting the paper, or the lower rating stands. Until both
have scored it and every gap is settled, a paper shows its ratings and no total. An
optional third rating is shown beside the score and never changes it. This
module checks the score files and writes the public list. It never rates anything.

The questions, the ladder and the steps are in docs/staletoast-paper-scoring.md.
Repositories are not scored here: the wording has only been tested on papers.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import build_catalogs
from intake_state import IntakeState

RUBRIC = "source-rubric-v4"
DOCS = Path(__file__).resolve().parents[1] / "docs"
FOLDER = "staletoast-paper-scores"
LIST = "staletoast-scored-papers.md"
QUESTIONS = {"fair": "Fair comparison", "setting": "Real setting", "holds": "Holds up", "checkable": "Checkable"}
UNKNOWN = "unknown"
FAMILIES = ("anthropic", "openai", "google", "meta", "xai")
KNOWN_AGENTS = {"claude": "anthropic", "codex": "openai", "gpt": "openai", "gemini": "google", "llama": "meta", "grok": "xai"}
READ = ("full text and appendices", "full text without appendices", "partial text", "abstract only")
SETTLED_BY = ("proof", "lower stands")


def _text(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} must be filled in")


def _link(value, where):
    if not isinstance(value, str) or not re.fullmatch(r"https://[^\s()|<>]+", value):
        raise ValueError(f"{where} must be a plain https link")


def _keys(value, expected, where):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError(f"{where} must have exactly: {', '.join(expected)}")


def _rating(value, where):
    if value != UNKNOWN and (type(value) is not int or not 0 <= value <= 4):
        raise ValueError(f"{where} must be 0 to 4 or '{UNKNOWN}'")


def _check_scorer(scorer, where):
    _keys(scorer, ("agent", "family", "date", "answer", "read", "claim", "result", "saw_other_rating", "ratings", "claims_too_much"), where)
    for field in ("agent", "claim", "result"):
        _text(scorer[field], f"{where} {field}")
    if scorer["family"] not in FAMILIES:
        raise ValueError(f"{where} family must be one of: {', '.join(FAMILIES)}")
    for name, family in KNOWN_AGENTS.items():
        if name in scorer["agent"].lower() and family != scorer["family"]:
            raise ValueError(f"{where} is {scorer['agent']}, which is not from {scorer['family']}")
    _link(scorer["answer"], f"{where} answer")
    if type(scorer["saw_other_rating"]) is not bool:
        raise ValueError(f"{where} saw_other_rating must be true or false")
    if scorer["read"] not in READ:
        raise ValueError(f"{where} read must be one of: {', '.join(READ)}")
    if not isinstance(scorer["date"], str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", scorer["date"]):
        raise ValueError(f"{where} date must use YYYY-MM-DD")
    try:
        date.fromisoformat(scorer["date"])
    except ValueError as error:
        raise ValueError(f"{where} date is not a real day: {error}") from error
    _keys(scorer["ratings"], QUESTIONS, f"{where} ratings")
    for name, item in scorer["ratings"].items():
        _keys(item, ("rating", "evidence"), f"{where} {name}")
        _rating(item["rating"], f"{where} {name}")
        _text(item["evidence"], f"{where} {name} evidence")
    warning = scorer["claims_too_much"]
    _keys(warning, ("answer", "quote", "unsupported_by"), f"{where} claims_too_much")
    if type(warning["answer"]) is not bool:
        raise ValueError(f"{where} claims_too_much answer must be true or false")
    if warning["answer"]:
        _text(warning["quote"], f"{where} quoted sentence")
        _text(warning["unsupported_by"], f"{where} result that doesn't support the sentence")
    elif warning["quote"] or warning["unsupported_by"]:
        raise ValueError(f"{where} quotes a sentence but answers no")


def _check_settled(item, pair, where):
    _keys(item, ("rating", "by", "quote", "agreed", "note"), where)
    _rating(item["rating"], where)
    _text(item["note"], f"{where} note")
    if item["by"] not in SETTLED_BY:
        raise ValueError(f"{where} by must be one of: {', '.join(SETTLED_BY)}")
    if UNKNOWN in pair and pair[0] == pair[1]:
        raise ValueError(f"{where} is unknown to both scorers, so there is no rating to settle on")
    known = [rating for rating in pair if rating != UNKNOWN]
    if item["by"] == "proof":
        _text(item["quote"], f"{where} quoted proof")
        if item["rating"] == UNKNOWN:
            raise ValueError(f"{where} settled by proof needs a rating")
        _link(item["agreed"], f"{where} link to the other scorer agreeing")
        if item["rating"] > max(known) or (len(known) == 2 and item["rating"] < min(known)):
            raise ValueError(f"{where} must land between the two ratings, or no higher than the only known one")
    elif len(known) != 2 or item["rating"] != min(known):
        raise ValueError(f"{where} 'lower stands' needs two known ratings and keeps the lower one")


def _check_third(third, scorers, where):
    _check_scorer(third, f"{where} third rating")
    if len(scorers) != 2:
        raise ValueError(f"{where} needs both scorers before a third rating")
    if third["family"] in {s["family"] for s in scorers}:
        raise ValueError(f"{where} third rating must come from a model family that hasn't scored it")
    if third["answer"] in {s["answer"] for s in scorers}:
        raise ValueError(f"{where} third rating needs its own answer link")


def assess(card):
    """Check one score file and return what may be shown for it."""
    where = str(card.get("id", "score file")) if isinstance(card, dict) else "score file"
    if not isinstance(card, dict):
        raise ValueError(f"{where} must be an object")
    _keys({key: value for key, value in card.items() if key != "third"},
          ("id", "rubric", "source", "version", "scorers", "settled"), where)
    if card["rubric"] != RUBRIC:
        raise ValueError(f"{where} was not scored on {RUBRIC}")
    _link(card["source"], f"{where} source")
    _text(card["version"], f"{where} version")
    if "arxiv.org/" in card["source"] and not card["source"].endswith(card["version"]):
        raise ValueError(f"{where} source must link to the version it names")
    if "arxiv.org/" in card["source"] and not re.fullmatch(r"v\d+", card["version"]):
        raise ValueError(f"{where} version must look like v1")
    if not isinstance(card["scorers"], list) or not 1 <= len(card["scorers"]) <= 2:
        raise ValueError(f"{where} needs one or two scorers")
    for number, scorer in enumerate(card["scorers"], 1):
        _check_scorer(scorer, f"{where} scorer {number}")
    if not isinstance(card["settled"], dict) or not set(card["settled"]) <= set(QUESTIONS):
        raise ValueError(f"{where} settles an unknown question")

    if "third" in card:
        _check_third(card["third"], card["scorers"], where)

    flags = [s["claims_too_much"]["quote"] for s in card["scorers"] if s["claims_too_much"]["answer"]]
    result = dict(id=card["id"], total=None, matched=None, ratings={}, quotes=flags, flagged=len(flags), third=card.get("third"),
                  scorers=len(card["scorers"]), read=max((s["read"] for s in card["scorers"]), key=READ.index))
    if len(card["scorers"]) == 1:
        if card["settled"]:
            raise ValueError(f"{where} has nothing to settle with one scorer")
        result["ratings"] = {name: card["scorers"][0]["ratings"][name]["rating"] for name in QUESTIONS}
        result["status"] = "one scorer"
        return result

    first, second = card["scorers"]
    if first["family"] == second["family"]:
        raise ValueError(f"{where} needs scorers from two different model families")
    if first["answer"] == second["answer"]:
        raise ValueError(f"{where} needs a separate answer link for each scorer")
    open_gaps = matched = 0
    for name in QUESTIONS:
        pair = [s["ratings"][name]["rating"] for s in (first, second)]
        same = pair[0] == pair[1] and pair[0] != UNKNOWN
        matched += same
        if same:
            if name in card["settled"]:
                raise ValueError(f"{where} {name} already matched, so there is nothing to settle")
            result["ratings"][name] = pair[0]
        elif name in card["settled"]:
            _check_settled(card["settled"][name], pair, f"{where} {name}")
            result["ratings"][name] = card["settled"][name]["rating"]
        elif pair[0] == pair[1]:
            result["ratings"][name] = UNKNOWN
        else:
            open_gaps += 1
            result["ratings"][name] = f"{pair[0]} or {pair[1]}"
    result["matched"] = matched
    if first["saw_other_rating"] or second["saw_other_rating"]:
        result["status"] = "not scored blind"
    elif open_gaps:
        result["status"] = "gaps not settled"
    elif UNKNOWN in result["ratings"].values():
        result["status"] = "not fully checked"
    elif "abstract only" in (first["read"], second["read"]):
        result["status"] = "abstract only"
    else:
        result["status"] = "final"
        result["total"] = sum(result["ratings"].values()) * 100 / (4 * len(QUESTIONS))
    return result


def _same_paper(source, listed):
    """The score may name a version the catalog link leaves out, but it must be the same paper."""
    return re.sub(r"v\d+$", "", source) == re.sub(r"v\d+$", "", listed)


def load(docs=DOCS, catalog=None):
    """Every score file, checked against the catalog. A bad file stops the run."""
    held = IntakeState(docs).held_ids("research")
    records = {row["id"]: row for row in (catalog if catalog is not None else build_catalogs.research_catalog(docs))}
    scored = []
    for path in sorted((docs / FOLDER).glob("*.json")):
        card = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(card, dict) or card.get("id") != path.stem:
            raise ValueError(f"{path.name} must be named after its record ID")
        if card["id"] in held:
            assess(card)  # A held paper leaves the list like it leaves the catalog, but its file must stay valid.
            continue
        if card["id"] not in records:
            raise ValueError(f"{path.name} is not a paper in the research catalog")
        if not _same_paper(str(card.get("source")), records[card["id"]]["url"]):
            raise ValueError(f"{path.name} links to a different paper than the catalog does")
        scored.append(dict(assess(card), title=records[card["id"]]["title"], source=card["source"], version=card["version"]))
    return sorted(scored, key=lambda item: (item["total"] is None, -(item["total"] or 0), item["id"]))


def _cell(value):
    return " ".join(str(value).split()).replace("|", "\\|")


def _third(third):
    if third is None:
        return "None"
    notes = [", ".join(f"{label} {third['ratings'][name]['rating']}" for name, label in QUESTIONS.items())]
    if third["claims_too_much"]["answer"]:
        notes.append(f'says it claims too much: "{third["claims_too_much"]["quote"]}"')
    if third["read"] != READ[0]:
        notes.append(f"read {third['read']}")
    if third["saw_other_rating"]:
        notes.append("not blind")
    return _cell(f"{third['agent']}: {'; '.join(notes)}")


def render(scored):
    lines = [
        "# Scored papers", "",
        "<!-- generated by site/source_rubric.py; edit the files in docs/staletoast-paper-scores instead -->", "",
        f"Papers rated on the source rubric (`{RUBRIC}`). [How a paper is scored](staletoast-paper-scoring.md).", "",
        "A total appears only after two scorers from different model families have rated the paper and every gap is settled. "
        "**Matched** is how many of the four ratings agreed before settling, so a low number means the total is less certain. "
        "**Read** is the least that either scorer read. **Claims too much** is a warning and never changes the total. "
        "**Third rating** is an optional extra opinion from another model family. It never changes any other column.", ""]
    if not scored:
        return "\n".join(lines + ["No paper has been scored on this rubric yet.", ""])
    lines += ["| Paper | Score of 100 | Matched | " + " | ".join(QUESTIONS.values()) + " | Read | Claims too much | Third rating |",
              "| --- | --- | --- | " + "--- | " * len(QUESTIONS) + "--- | --- | --- |"]
    for item in scored:
        total = f"{item['total']:g}" if item["total"] is not None else f"No total: {item['status']}"
        matched = f"{item['matched']} of {len(QUESTIONS)}" if item["matched"] is not None else "one scorer"
        warning = "No"
        if item["flagged"]:
            quotes = "; ".join(f'"{_cell(quote)}"' for quote in item["quotes"])
            warning = f"Yes, said {item['flagged']} of {item['scorers']}: {quotes}"
        ratings = " | ".join(str(item["ratings"][name]) for name in QUESTIONS)
        lines.append(f"| {item['id']}: [{_cell(item['title'])}]({item['source']}) ({_cell(item['version'])}) "
                     f"| {total} | {matched} | {ratings} | {_cell(item['read'])} | {warning} | {_third(item['third'])} |")
    return "\n".join(lines + [""])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the paper score files, or rewrite the public list.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    scored = load()
    target = DOCS / LIST
    if args.write:
        target.write_text(render(scored), encoding="utf-8")
    elif target.read_text(encoding="utf-8") != render(scored):
        print(f"{LIST} is out of date. Run: python site/source_rubric.py --write", file=sys.stderr)
        return 1
    print(f"{len(scored)} paper score files are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
