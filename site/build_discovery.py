"""Build dated editorial charts from the owning public research ledgers.

Standard library only. No network, execution of upstream code, or adoption writes.
"""
from __future__ import annotations

import argparse
import collaboration_rubric as rubric
import copy
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from ledger_markdown import source_link
from intake_state import IntakeState

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = ROOT / "site"
HISTORY = DOCS / "staletoast-chart-history"
METHOD = "editorial-routing-v1"
METHOD_JUDGED = "collaborative-intelligence-v2"


def correct_source_links(edition, records):
    result = copy.deepcopy(edition)
    seen = set()
    for record in records:
        if record['edition_date'] != edition['edition_date']:
            continue
        if record['id'] in seen:
            raise ValueError('duplicate chart source-link correction')
        seen.add(record['id'])
        rows = result['charts']['research']['entries']
        target = next((row for row in rows if row['id'] == record['id']), None)
        if target is None or target['url'] not in {record['original_url'], record['corrected_url']}:
            raise ValueError('chart correction does not match its source record')
        if record['ledger_sha256'] != edition.get('source_hashes', {}).get('research_source_sha256'):
            raise ValueError('chart correction is not bound to the frozen source ledger')
        title, url = source_link(record['source_excerpt'])
        if title != target['title'] or url != record['corrected_url']:
            raise ValueError('chart correction differs from its cited source excerpt')
        if date.fromisoformat(record['recorded_date']).isoformat() != record['recorded_date']:
            raise ValueError('chart correction date must use YYYY-MM-DD')
        target['url'] = public_url(url)
        target['source_link_correction'] = dict(recorded_date=record['recorded_date'],
                                               reason=record['reason'], original_url=record['original_url'],
                                               evidence_url=public_url(record['evidence_url']))
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_text(encoding="utf-8").encode("utf-8")).hexdigest()


def public_url(value):
    parsed = urlparse(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("a public HTTPS source URL is required")
    return value


def editions(history=None):
    history = history or HISTORY
    result = []
    for path in sorted(history.glob("*.json")):
        record = read(path)
        if date.fromisoformat(record["edition_date"]).isoformat() != record["edition_date"]:
            raise ValueError("chart dates must use YYYY-MM-DD")
        if path.stem != record["edition_date"] or record.get("method_version") not in (METHOD, rubric.METHOD, METHOD_JUDGED):
            raise ValueError("chart history identity or method mismatch")
        for kind in ("research", "repositories"):
            rows = record["charts"][kind]["entries"]
            if len(rows) > 100 or len({r["id"] for r in rows}) != len(rows):
                raise ValueError("chart history has duplicate IDs or exceeds 100")
            if [r["position"] for r in rows] != list(range(1, len(rows) + 1)):
                raise ValueError("chart positions are not contiguous")
        result.append(record)
    return result


def make_edition(edition_date, priorities, landscape, prior_editions, held_repository_ids=None, *, cards=None):
    if date.fromisoformat(edition_date).isoformat() != edition_date:
        raise ValueError("chart dates must use YYYY-MM-DD")
    if prior_editions and edition_date <= prior_editions[-1]["edition_date"]:
        raise ValueError("new chart editions must follow the latest frozen date")
    repositories = {row["id"]: row for row in landscape["repositories"]}
    if len(repositories) != len(landscape["repositories"]):
        raise ValueError("duplicate source repository IDs")
    held = set(held_repository_ids or ())
    if not held <= repositories.keys():
        raise ValueError("held repository is absent from the retained ledger")
    repositories = {identity: row for identity, row in repositories.items() if identity not in held}
    for kind in ("research", "repositories"):
        ids = [row["id"] for row in priorities[kind]]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate priority IDs")
    if {row["id"] for row in priorities["repositories"]} != set(repositories):
        raise ValueError("repository priorities do not cover the ledger")
    result = dict(schema_version=1, edition_date=edition_date, method_version=METHOD if cards is None else rubric.METHOD,
                  question=priorities["named_question"], charts={})
    if cards is not None:
        result["scorecards_sha256"] = hashlib.sha256(json.dumps(cards, sort_keys=True).encode()).hexdigest()
    used_cards = set()
    for kind in ("research", "repositories"):
        eligible = [row for row in priorities[kind]
                    if (kind == "research" and not row.get("automated_screen", False) and row.get("appraisal_state") != "automated-screen") or
                       (kind == "repositories" and row["review_depth"] == "readme-screened" and row.get("appraisal_state") != "automated-screen")]
        # Tied priority groups remain visible; position is a display order, not a score.
        eligible.sort(key=lambda row: (row["priority_key"], row["id"]))
        if cards is not None:
            used_cards.update(row["id"] for row in eligible if row["id"] in cards)
            eligible, provisional = rubric.prepare(eligible, cards, repositories_by_id=repositories if kind == "repositories" else None)
        last = {row["id"]: row for row in prior_editions[-1]["charts"][kind]["entries"]} if prior_editions else {}
        entries = []
        for position, row in enumerate(eligible[:100], 1):
            old = last.get(row["id"])
            appearances = [entry for edition in prior_editions
                           for entry in edition["charts"][kind]["entries"] if entry["id"] == row["id"]]
            entry = dict(id=row["id"], position=position, title=row.get("title", row.get("repository")),
                         url=public_url(row["url"]), claims=row["claims"], family=row["family"],
                         priority_group=row["appraisal_priority_rank"], reason=f"Relevant to {row['priority_claim']}; {row['review_depth']} evidence",
                         evidence_depth=row["review_depth"], previous_position=old["position"] if old else None,
                         movement=old["position"] - position if old else None,
                         entry_state="continuing" if old else ("reentry" if appearances else "new"),
                         peak_position=min([position] + [entry["position"] for entry in appearances]),
                         appearances=len(appearances) + 1)
            if kind == "research":
                entry.update(record_state=row["record_state"], directness=row["directness"], horizon=row["horizon"])
            else:
                source = repositories[row["id"]]
                entry.update(snapshot_commit=source["snapshot_commit"], reviewed_date=source["snapshot_date"],
                             category=source["category"], license_status=source["license_status"],
                             stars_observed=source["stars_observed"], stars_observed_date=source.get("popularity_observed_date", source.get("stars_observed_date", landscape["popularity_observed_date"])))
            if cards is not None:
                entry["rubric_score"] = row["rubric_score"]
                entry["reason"] = rubric.format_rubric_reason(row["rubric_score"])
            entries.append(entry)
        cutoff = eligible[99]["appraisal_priority_rank"] if len(eligible) >= 100 else None
        result["charts"][kind] = dict(eligible_count=len(eligible), archive_count=len(priorities[kind]), entries=entries,
                                      cutoff_tied_outside_chart=sum(row["appraisal_priority_rank"] == cutoff for row in eligible[100:]) if cutoff else 0,
                                      off_chart_ids=[row["id"] for row in eligible[100:]])
        if cards is not None:
            chart = result["charts"][kind]
            chart["complete_scorecards"] = len(eligible)
            chart["eligible_count"] += len(provisional)
            chart["provisional"] = provisional
    if cards is not None and set(cards) != used_cards:
        raise ValueError("scorecard ID outside current chart eligibility")
    return result


def verify_publishable(edition):
    if edition["method_version"] == METHOD_JUDGED:
        shortfalls = [f"{name}: {len(chart['entries'])}/{min(100, chart['judged_count'])} judged entries"
                      for name, chart in edition["charts"].items()
                      if chart["judged_count"] <= 0 or len(chart["entries"]) < min(100, chart["judged_count"])]
        if shortfalls:
            raise ValueError(f"the judged Hot 100 has unfilled places ({'; '.join(shortfalls)})")
        return
    if edition["method_version"] != rubric.METHOD:
        return
    shortfalls = []
    for name, chart in edition["charts"].items():
        if chart["eligible_count"] <= 0:
            shortfalls.append(f"{name}: 0 eligible records")
            continue
        needed = min(100, chart["eligible_count"])
        actual = len(chart["entries"])
        if actual < needed:
            shortfalls.append(f"{name}: {actual}/{needed} complete")
    if shortfalls:
        raise ValueError(
            "too few completed scorecards to fill the eligible Hot 100 places "
            f"({'; '.join(shortfalls)})"
        )


def freeze(path, edition):
    verify_publishable(edition)
    if path.exists():
        if read(path) != edition:
            raise ValueError("a frozen chart edition cannot be overwritten")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(edition, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--edition-date")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    previous = editions()
    correction_path = DOCS / 'staletoast-chart-link-corrections.json'
    correction_catalog = read(correction_path) if correction_path.exists() else {'schema_version': '1.0', 'records': []}
    if correction_catalog.get('schema_version') != '1.0':
        raise ValueError('unsupported chart source-link correction version')
    corrections = correction_catalog['records']
    if args.edition_date:
        priorities = read(DOCS / "staletoast-appraisal-priorities.json")
        sources = {"research_source_sha256": "collaborative-intelligence-research-ledger.md",
                   "appraisal_source_sha256": "collaborative-intelligence-source-appraisals.md",
                   "repository_source_sha256": "collaborative-intelligence-repository-landscape.json"}
        if any(priorities[field] != digest(DOCS / name) for field, name in sources.items()):
            raise ValueError("appraisal priorities are stale; rebuild before freezing an edition")
        earlier = [record for record in previous if record["edition_date"] < args.edition_date]
        state = IntakeState(DOCS)
        if any(priorities.get(field) != value for field, value in state.source_hashes().items()):
            raise ValueError("appraisal priorities have stale intake or held-source hashes")
        held_all = state.held_ids('research') | state.held_ids('repository')
        landscape = read(DOCS / "collaborative-intelligence-repository-landscape.json")
        import judged_chart
        if args.edition_date >= judged_chart.FIRST_EDITION:
            edition = judged_chart.build(DOCS, args.edition_date, priorities, landscape, earlier, state)
        else:
            edition = make_edition(args.edition_date, priorities, landscape, earlier, state.held_ids('repository'),
                                   cards=rubric.load_cards_through(DOCS, args.edition_date, held_ids=held_all)
                                   if args.edition_date >= rubric.FIRST_EDITION else None)
        edition["source_hashes"] = {field: priorities[field] for field in sources}
        path = HISTORY / f"{args.edition_date}.json"
        if args.check:
            if not path.exists() or correct_source_links(read(path), corrections) != correct_source_links(edition, corrections):
                raise ValueError("frozen edition is missing or differs; check mode does not write")
        else:
            if path.exists():
                if correct_source_links(read(path), corrections) != correct_source_links(edition, corrections):
                    raise ValueError('a frozen chart edition cannot be overwritten')
            else:
                freeze(path, edition)
        previous = editions()
    if not previous:
        raise ValueError("no frozen chart edition; supply --edition-date")
    for record in corrections:
        if record['edition_date'] not in {edition['edition_date'] for edition in previous}:
            raise ValueError('correction targets an unknown chart edition')
    previous = [correct_source_links(edition, corrections) for edition in previous]
    charts = dict(latest=previous[-1], history=[dict(edition_date=row["edition_date"], method_version=row["method_version"], charts=row["charts"]) for row in previous])
    for name, payload in (("charts.json", charts),):
        path = SITE / "data" / name
        text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                raise ValueError(f"generated {name} is stale")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
    print(f"discovery: research={len(charts['latest']['charts']['research']['entries'])} repositories={len(charts['latest']['charts']['repositories']['entries'])} editions={len(previous)}")


if __name__ == "__main__":
    main()
