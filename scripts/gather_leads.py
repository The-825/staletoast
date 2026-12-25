"""Gather public source leads and measure star and citation growth.

Standard library only. Reads public metadata from GitHub search, arXiv and
OpenAlex. Opens no repository or paper, runs no upstream code, and assigns no
rating. A lead is a pointer for a later appraisal.

Usage: python scripts/gather_leads.py --out DIR [--date YYYY-MM-DD]

DIR keeps bank.json (every lead ever found, never trimmed), history.json (dated
counts), one dated receipt per day and latest.md.
Exits 1 when a source failed, after saving what the others returned.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ingest_intake  # noqa: E402

CAP = 50  # leads per category per day, from docs/staletoast-candidate-intake.md
WINDOWS = (1, 7, 30)
KEEP_DAYS = 35
NEW_DAYS = 30
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV_ABS = re.compile(r"arxiv\.org/abs/(\d{4}\.\d{4,5})(?:v(\d+))?", re.I)


def fetch(url: str, headers: dict | None = None) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "staletoast-lead-gatherer", **(headers or {})})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            if attempt == 2 or error.code not in (403, 429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(20 * (attempt + 1))
    raise AssertionError("unreachable")


def clean(text: str) -> str:
    """Third-party text goes into a public page, so drop anything that can act as markup."""
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    return re.sub(r"\s+", " ", re.sub(r"[|\[\]<>`@*_\\]", " ", text)).strip()[:200]


def github_leads(query: str, today: date, get=fetch) -> list[dict]:
    token = os.environ.get("GH_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    recent = today - timedelta(days=NEW_DAYS)
    found = {}
    for scope in (f"created:>={recent}", f"created:<{recent} pushed:>={recent}"):
        params = urllib.parse.urlencode({"q": f"{query} {scope}", "sort": "stars", "order": "desc", "per_page": 50})
        for item in json.loads(get(f"https://api.github.com/search/repositories?{params}", headers))["items"]:
            if item["fork"] or item["archived"]:
                continue
            key = "github:" + item["full_name"].lower()
            found[key] = {
                "key": key,
                "title": item["full_name"],
                "url": item["html_url"],
                "created": item["created_at"][:10],
                "count": item["stargazers_count"],
            }
        time.sleep(2.5)  # GitHub allows 30 searches a minute
    return list(found.values())


def arxiv_leads(query: str, get=fetch) -> list[dict]:
    params = urllib.parse.urlencode({
        "search_query": query, "sortBy": "submittedDate", "sortOrder": "descending", "max_results": 30})
    found = []
    for entry in ET.fromstring(get(f"https://export.arxiv.org/api/query?{params}")).iter(ATOM + "entry"):
        match = ARXIV_ABS.search(entry.findtext(ATOM + "id") or "")
        if not match:
            raise ValueError("arXiv returned an entry without a paper identifier")
        number, version = match.group(1), match.group(2) or "1"
        found.append({
            "key": "arxiv:" + number,
            "title": clean(entry.findtext(ATOM + "title") or ""),
            "url": f"https://arxiv.org/abs/{number}v{version}",
            "created": (entry.findtext(ATOM + "published") or "")[:10],
            "count": None,
        })
    time.sleep(3.5)  # arXiv asks for three seconds between calls
    return found


def citation_counts(numbers: list[str], get=fetch) -> dict[str, int]:
    counts: dict[str, int] = {}
    for start in range(0, len(numbers), 50):
        batch = numbers[start:start + 50]
        params = urllib.parse.urlencode({
            "filter": "doi:" + "|".join("10.48550/arxiv." + n for n in batch),
            "select": "cited_by_count,locations", "per-page": 100})
        for work in json.loads(get(f"https://api.openalex.org/works?{params}"))["results"]:
            # A published paper reports its journal DOI, so match on the arXiv copy.
            for location in work["locations"]:
                match = ARXIV_ABS.search(location.get("landing_page_url") or "")
                if match and match.group(1) in batch:
                    counts[match.group(1)] = max(counts.get(match.group(1), 0), work["cited_by_count"])
        time.sleep(0.5)
    return counts


def growth(series: dict[str, int], today: date) -> dict[str, int | None]:
    """Change since the last reading at least N days old and no more than N + 3 days old."""
    now = series.get(today.isoformat())
    result = {}
    for days in WINDOWS:
        old = [series[d] for d in (
            (today - timedelta(days=days + slack)).isoformat() for slack in range(4)) if d in series]
        result[f"{days}d"] = now - old[0] if now is not None and old else None
    return result


def rank(row: dict, today: date) -> tuple:
    rises = [row["growth"][f"{d}d"] / d for d in WINDOWS if row["growth"][f"{d}d"] is not None]
    if not rises and row["count"] is not None and row["created"]:
        # Before a second reading exists, average the count over the item's age.
        rises = [row["count"] / max(1, (today - date.fromisoformat(row["created"])).days)]
    newest = date.fromisoformat(row["created"]).toordinal() if row["created"] else 0
    return (-max(rises, default=0), -newest, row["key"])


def share_out(rows: list[dict], cap: int) -> list[dict]:
    """Take turns between scope components, so one popular topic cannot fill the day."""
    queues: dict[str, list[dict]] = {}
    for row in rows:
        for component in row["components"]:
            queues.setdefault(component, []).append(row)
    chosen: dict[str, dict] = {}
    while len(chosen) < cap and any(queues.values()):
        for queue in queues.values():
            while queue and queue[0]["key"] in chosen:
                queue.pop(0)
            if queue and len(chosen) < cap:
                row = queue.pop(0)
                chosen[row["key"]] = row
    return list(chosen.values())


def deposit(bank: dict[str, dict], found: list[dict], known: set[str], today: date) -> dict[str, dict]:
    """Add every lead to the bank, including those over the daily cap. Nothing leaves it."""
    updated = dict(bank)
    for row in found:
        old = updated.get(row["key"], {})
        updated[row["key"]] = {
            "title": row["title"], "url": row["url"], "created": row["created"],
            "count": old.get("count") if row["count"] is None else row["count"],
            "components": sorted({*old.get("components", []), *row["components"]}),
            "first_seen": old.get("first_seen", today.isoformat()), "last_seen": today.isoformat()}
    return {key: {**updated[key], "in_catalog": key in known} for key in sorted(updated)}


def bank_size(bank: dict[str, dict]) -> dict[str, int]:
    """Banked sources still waiting for a first read."""
    return {kind: sum(k.startswith(prefix) and not row["in_catalog"] for k, row in bank.items())
            for kind, prefix in (("repositories", "github:"), ("papers", "arxiv:"))}


def dump_bank(bank: dict[str, dict]) -> str:
    """One lead per line, so each day's change stays small."""
    return "{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v)}" for k, v in bank.items()) + "\n}\n"


def gather(config: dict, known: set[str], history: dict, today: date, get=fetch,
           bank: dict | None = None) -> tuple[dict, dict, dict]:
    pools: dict[str, dict[str, dict]] = {"repositories": {}, "papers": {}}
    searches, failures = [], []
    for query in config["queries"]:
        for kind, search in (("repositories", lambda q: github_leads(q, today, get)),
                             ("papers", lambda q: arxiv_leads(q, get))):
            try:
                rows = search(query[kind])
            except Exception as error:
                failures.append(f"{kind} search for {query['component']}: {type(error).__name__}: {error}")
                continue
            searches.append({"component": query["component"], "kind": kind, "query": query[kind], "results": len(rows)})
            for row in rows:
                pools[kind].setdefault(row["key"], {**row, "components": []})["components"].append(query["component"])

    tracked = {k for k in known if k.startswith("arxiv:")} | set(pools["papers"])
    numbers = sorted(n for n in (k.split(":", 1)[1] for k in tracked) if re.fullmatch(r"\d{4}\.\d{4,5}", n))
    try:
        cited = citation_counts(numbers, get)
    except Exception as error:
        failures.append(f"citation counts: {type(error).__name__}: {error}")
        cited = {}
    for number, count in cited.items():
        if "arxiv:" + number in pools["papers"]:
            pools["papers"]["arxiv:" + number]["count"] = count

    readings = {row["key"]: row["count"] for pool in pools.values() for row in pool.values() if row["count"] is not None}
    readings.update({"arxiv:" + number: count for number, count in cited.items()})
    oldest = (today - timedelta(days=KEEP_DAYS)).isoformat()
    updated = {}
    for key in history.keys() | readings.keys():
        series = {d: c for d, c in history.get(key, {}).items() if d >= oldest}
        if key in readings:
            series[today.isoformat()] = readings[key]
        if series:
            updated[key] = dict(sorted(series.items()))

    receipt = {
        "date": today.isoformat(),
        "authority": config["authority"],
        "searches": searches,
        "failures": failures,
        "cap_per_category": CAP,
        "leads": {},
        "already_recorded": {},
        "over_cap": {},
        "rising_recorded_papers": [],
    }
    for kind, pool in pools.items():
        rows = [{**row, "growth": growth(updated.get(row["key"], {}), today)} for row in pool.values()]
        fresh = sorted((r for r in rows if r["key"] not in known), key=lambda r: rank(r, today))
        receipt["leads"][kind] = share_out(fresh, CAP)
        receipt["over_cap"][kind] = max(0, len(fresh) - CAP)
        receipt["already_recorded"][kind] = len(rows) - len(fresh)
    rising = [{"key": k, "count": readings[k], "growth": growth(updated[k], today)}
              for k in readings if k in known and k.startswith("arxiv:")]
    rising = [r for r in rising if any(r["growth"].values())]
    rising.sort(key=lambda r: (-max(v or 0 for v in r["growth"].values()), r["key"]))
    receipt["rising_recorded_papers"] = rising[:20]
    banked = deposit(bank or {}, [row for pool in pools.values() for row in pool.values()], known, today)
    receipt["bank"] = bank_size(banked)
    receipt["bank_added"] = len(banked.keys() - (bank or {}).keys())
    return receipt, dict(sorted(updated.items())), banked


def render(receipt: dict) -> str:
    show = lambda value: "not yet" if value is None else f"{value:+d}"
    lines = [
        f"# Source leads for {receipt['date']}", "",
        "Found by automated search. Nobody has read or rated these. Names and titles come from their authors and may be misleading.",
        "Star and citation counts help decide what to read next. They say nothing about quality.", "",
        f"The bank (`bank.json`) holds {receipt['bank']['repositories']} repositories and {receipt['bank']['papers']} papers "
        f"not yet in the catalog. {receipt['bank_added']} sources were added today.", ""]
    if receipt["failures"]:
        lines += ["## Searches that failed", ""] + [f"- {clean(f)}" for f in receipt["failures"]] + [""]
    for kind, unit in (("repositories", "Stars"), ("papers", "Citations")):
        lines += [f"## New {kind}", "",
                  f"{len(receipt['leads'][kind])} listed, {receipt['over_cap'][kind]} more kept only in the bank, "
                  f"{receipt['already_recorded'][kind]} already in the catalog.", "",
                  f"| Lead | Date | {unit} | 1 day | 7 days | 30 days | Scope |", "| --- | --- | ---: | ---: | ---: | ---: | --- |"]
        for row in receipt["leads"][kind]:
            count = "unknown" if row["count"] is None else row["count"]
            lines.append(f"| [{clean(row['title']) if kind == 'papers' else row['title']}]({row['url']}) | {row['created']} | {count} | "
                         + " | ".join(show(row["growth"][f"{d}d"]) for d in WINDOWS)
                         + f" | {', '.join(row['components'])} |")
        lines.append("")
    if receipt["rising_recorded_papers"]:
        lines += ["## Catalog papers gaining citations", "", "| Paper | Citations | 1 day | 7 days | 30 days |",
                  "| --- | ---: | ---: | ---: | ---: |"]
        for row in receipt["rising_recorded_papers"]:
            number = row["key"].split(":", 1)[1]
            lines.append(f"| [arXiv {number}](https://arxiv.org/abs/{number}) | {row['count']} | "
                         + " | ".join(show(row["growth"][f"{d}d"]) for d in WINDOWS) + " |")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(timezone.utc).date())
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    history_path = args.out / "history.json"
    history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
    bank_path = args.out / "bank.json"
    bank = json.loads(bank_path.read_text(encoding="utf-8")) if bank_path.exists() else {}
    config = json.loads((ROOT / "docs" / "staletoast-lead-queries.json").read_text(encoding="utf-8"))
    known = set(ingest_intake._load_corpus_index(ROOT / "docs")["by_key"])
    receipt, updated, banked = gather(config, known, history, args.date, bank=bank)
    dump = lambda value: json.dumps(value, indent=1, ensure_ascii=True) + "\n"
    history_path.write_text(json.dumps(updated, separators=(",", ":")) + "\n", encoding="utf-8")
    bank_path.write_text(dump_bank(banked), encoding="utf-8")
    (args.out / f"{args.date}.json").write_text(dump(receipt), encoding="utf-8")
    (args.out / "latest.md").write_text(render(receipt), encoding="utf-8")
    print(f"leads {args.date}: repositories={len(receipt['leads']['repositories'])} "
          f"papers={len(receipt['leads']['papers'])} bank={sum(receipt['bank'].values())} failures={len(receipt['failures'])}")
    for failure in receipt["failures"]:
        print(f"::error::{clean(failure)}")
    return 1 if receipt["failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
