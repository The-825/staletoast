"""Admission scorecards bound to the catalog evidence used to rate each record."""

from datetime import date, timedelta
import hashlib
import json
import re

from collaboration_rubric import ANCHOR_REVISION, assess, assess_repository, load_cards

BASELINE = "2026-11-23"


def eligible(row, category):
    if row.get("appraisal_state") == "automated-screen":
        return False
    if category == "research":
        return not row.get("automated_screen", False)
    return row["review_depth"] == "readme-screened"


def evidence_digests(docs):
    """Hash canonical rows, independent of checkout line endings and JSON layout."""
    from build_priorities import SOURCES, identified_rows, ledger_section
    ledger = ledger_section((docs / SOURCES["research_source_sha256"]).read_text(encoding="utf-8"))
    appraisal = (docs / SOURCES["appraisal_source_sha256"]).read_text(encoding="utf-8")
    sources = identified_rows(ledger, {6, 7})
    reviews = identified_rows(appraisal, {7, 8})
    if sources.keys() != reviews.keys():
        raise ValueError("research and appraisal IDs do not match")
    # Use canonical table spacing to preserve the existing fingerprints.
    def normalized(row):
        return "| " + " | ".join(row) + " |"

    evidence = {identity: [normalized(row), normalized(reviews[identity])]
                for identity, row in sources.items()}
    landscape = json.loads((docs / "collaborative-intelligence-repository-landscape.json").read_text(encoding="utf-8"))
    for row in landscape["repositories"]:
        # Popularity and its observation date do not support collaboration ratings.
        evidence[row["id"]] = {k: v for k, v in row.items()
                               if k not in {"stars_observed", "popularity_observed_date"}}
    return {key: hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                           separators=(",", ":")).encode()).hexdigest()
            for key, value in evidence.items()}


def repository_rows(docs):
    path = docs / "collaborative-intelligence-repository-landscape.json"
    return {row["id"]: row for row in json.loads(path.read_text(encoding="utf-8"))["repositories"]}


def check_bound(card, repositories):
    identity = card["id"]
    result = assess_repository(card, repositories[identity]) if identity in repositories else assess(card)
    if not result["evidence_bound"] or result["unresolved"] == 100:
        raise ValueError(f"{identity}: record at least one source-bound dimension rating")


def admission_cards(docs, edition_date, priorities):
    if edition_date <= BASELINE:
        return {}
    active = {row["id"] for category in ("research", "repositories")
              for row in priorities[category] if eligible(row, category)}
    cards = {}
    digests = evidence_digests(docs)
    repositories = repository_rows(docs)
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
        if identity not in digests or card["appraisal_sha256"] != digests[identity]:
            raise ValueError(f"{identity}: appraisal changed; reassess its scorecard")
        if "carry_from_edition" not in card and card.get("anchor_revision") != ANCHOR_REVISION:
            raise ValueError(f"{identity}: review each rating against the current rubric anchors")
        if "carry_from_edition" in card:
            if set(card) != {"id", "effective_from", "carry_from_edition", "appraisal_sha256"}:
                raise ValueError(f"{identity}: a carry record may contain only provenance metadata")
            origin = date.fromisoformat(card["carry_from_edition"])
            if origin >= first:
                raise ValueError(f"{identity}: invalid scorecard carry date")
            carried = load_cards(docs, origin.isoformat()).get(identity)
            if carried is None:
                raise ValueError(f"{identity}: missing original dated scorecard")
            card = {**carried, **card}
        check_bound(card, repositories)
        cards[identity] = card
    return cards


def check_admissions(docs, priorities):
    """The last routing-method chart defines the grandfathered population."""
    history = docs / "staletoast-chart-history"
    baseline = json.loads((history / (BASELINE + ".json")).read_text(encoding="utf-8"))
    latest = max(date.fromisoformat(path.stem) for path in history.glob("????-??-??.json"))
    upcoming = (latest + timedelta(days=7)).isoformat()
    cards = admission_cards(docs, upcoming, priorities)
    for path in history.glob("????-??-??.json"):
        if path.stem > BASELINE:
            check_edition(json.loads(path.read_text(encoding="utf-8")), baseline)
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
    if edition_date > BASELINE:
        history = docs / "staletoast-chart-history" / (BASELINE + ".json")
        if history.exists():
            baseline = json.loads(history.read_text(encoding="utf-8"))
            for category, chart in baseline["charts"].items():
                old = set(chart["off_chart_ids"]) | {row["id"] for row in chart["entries"]}
                missing = [row["id"] for row in priorities[category] if eligible(row, category)
                           and row["id"] not in old and row["id"] not in cards]
                if missing:
                    raise ValueError("missing admission scorecard for edition: " + ", ".join(sorted(missing)))
    overrides = load_cards(docs, edition_date)
    overlap = cards.keys() & overrides.keys()
    if overlap:
        repositories = repository_rows(docs)
        for identity in overlap:
            override = overrides[identity]
            if (override.get("anchor_revision") != ANCHOR_REVISION
                    or override.get("appraisal_sha256") != cards[identity]["appraisal_sha256"]):
                raise ValueError(f"{identity}: dated override needs current anchors and appraisal fingerprint")
            check_bound(override, repositories)
    cards.update(overrides)
    return cards


def check_edition(edition, baseline):
    for category, chart in edition["charts"].items():
        old = baseline["charts"][category]
        previous = set(old["off_chart_ids"]) | {row["id"] for row in old["entries"]}
        missing = [row["id"] for row in chart.get("provisional", [])
                   if row["id"] not in previous and row.get("status") != "partial-scorecard"]
        if missing:
            raise ValueError("missing admission scorecard for edition: " + ", ".join(sorted(missing)))
