"""Admission scorecards bound to the catalog evidence used to rate each record."""

from datetime import date, timedelta
import hashlib
import json
import re

from collaboration_rubric import assess, load_cards

BASELINE = "2026-11-23"


def eligible(row, category):
    if row.get("appraisal_state") == "automated-screen":
        return False
    if category == "research":
        return not row.get("automated_screen", False)
    return row["review_depth"] == "readme-screened"


def evidence_digests(docs):
    """Hash canonical rows, independent of checkout line endings and JSON layout."""
    evidence = {}
    for filename in ("collaborative-intelligence-research-ledger.md",
                     "collaborative-intelligence-source-appraisals.md"):
        for line in (docs / filename).read_text(encoding="utf-8").splitlines():
            match = re.match(r"^\| (C-\d+|\d+) \|", line)
            if match:
                evidence.setdefault(match[1], []).append(line)
    landscape = json.loads((docs / "collaborative-intelligence-repository-landscape.json").read_text(encoding="utf-8"))
    for row in landscape["repositories"]:
        # Popularity and its observation date do not support collaboration ratings.
        evidence[row["id"]] = {k: v for k, v in row.items()
                               if k not in {"stars_observed", "popularity_observed_date"}}
    return {key: hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                           separators=(",", ":")).encode()).hexdigest()
            for key, value in evidence.items()}


def admission_cards(docs, edition_date, priorities):
    if edition_date <= BASELINE:
        return {}
    active = {row["id"] for category in ("research", "repositories")
              for row in priorities[category] if eligible(row, category)}
    cards = {}
    digests = evidence_digests(docs)
    folder = docs / "staletoast-scorecards" / "admissions"
    for path in sorted(folder.glob("*.json")):
        card = json.loads(path.read_text(encoding="utf-8"))
        identity = card["id"]
        if identity != path.stem:
            raise ValueError(f"{path.name}: scorecard identity mismatch")
        first = date.fromisoformat(card["effective_from"])
        if first.isoformat() != card["effective_from"] or first.isoformat() <= BASELINE:
            raise ValueError(f"{identity}: invalid first edition")
        if first.isoformat() > edition_date or identity not in active:
            continue
        if card["appraisal_sha256"] != digests.get(identity):
            raise ValueError(f"{identity}: appraisal changed; reassess its scorecard")
        result = assess(card)
        if not result["evidence_bound"] or result["unresolved"] == 100:
            raise ValueError(f"{identity}: record at least one source-bound dimension rating")
        cards[identity] = card
    return cards


def check_admissions(docs, priorities):
    """The last routing-method chart defines the grandfathered population."""
    history = docs / "staletoast-chart-history"
    baseline = json.loads((history / (BASELINE + ".json")).read_text(encoding="utf-8"))
    latest = max(date.fromisoformat(path.stem) for path in history.glob("????-??-??.json"))
    upcoming = (latest + timedelta(days=7)).isoformat()
    cards = admission_cards(docs, upcoming, priorities)
    missing = set()
    for category, chart in baseline["charts"].items():
        grandfathered = set(chart["off_chart_ids"]) | {row["id"] for row in chart["entries"]}
        for row in priorities[category]:
            identity = row["id"]
            if eligible(row, category) and identity not in grandfathered and identity not in cards:
                missing.add(identity)
    if missing:
        raise ValueError("missing admission scorecard: " + ", ".join(sorted(missing)))


def cards_for_edition(docs, edition_date, priorities):
    cards = admission_cards(docs, edition_date, priorities)
    cards.update(load_cards(docs, edition_date))
    return cards
