"""Evidence-backed collaborative intelligence scoring for weekly editions."""

import json
import re
from pathlib import Path
from posixpath import normpath
from urllib.parse import unquote, urlsplit

METHOD = "collaborative-intelligence-v1"
FIRST_EDITION = "2026-11-23"
WEIGHTS = dict(direction=15, authority=15, coordination=20, execution=15,
               outcomes=15, evidence=15, contribution=5)
PATTERNS = {"one-human-one-agent", "one-human-many-agents", "many-humans-one-agent",
            "agent-to-agent", "many-humans-many-agents"}


ANCHOR_REVISION = "a557ce70c3ef4062f4dd71767bba79605b650302"
FINDING_DIRECTIONS = {
    "positive",
    "conditional",
    "null-or-negative",
    "design-only",
}

DIMENSIONS = {
    "direction": {
        "label": "Human goals and direction",
        "weight": 15,
        "question": "Can people express constraints, define success, and redirect work?",
        "anchors": {
            "0": "Checked absence or out of scope, with recorded reason.",
            "1": "Intended goal-setting or prompt steering described without workflow trace.",
            "2": "Worked example showing constraint expression or redirection.",
            "3": "Demonstrated human goal redirection under task change with known limits.",
            "4": "Compared against an alternative or failure case showing preserved human intent.",
        },
    },
    "authority": {
        "label": "Delegated authority and consent",
        "weight": 15,
        "question": "Do participants know who can commit, approve, intervene, or revoke?",
        "anchors": {
            "0": "Checked absence or out of scope, with recorded reason.",
            "1": "Nominal approval or policy gate described without revocation or scope detail.",
            "2": "Worked example separating recommendation from authorized action.",
            "3": "Function-bound authority and intervention demonstrated with explicit boundaries.",
            "4": "Tested against boundary violations, overreliance, or revocation scenarios.",
        },
    },
    "coordination": {
        "label": "Coordination and orchestration",
        "weight": 20,
        "question": "Do contributions change another participant's action and resolve handoffs or conflicts?",
        "anchors": {
            "0": "Checked absence or out of scope, with recorded reason.",
            "1": "Message passing or role topology described without handoff resolution evidence.",
            "2": "Worked handoff, shared state, or conflict-resolution example.",
            "3": "Demonstrated coordination gain or failure recovery across participants with stated limits.",
            "4": "Matched comparison isolating coordination mechanics from extra calls or shared context.",
        },
    },
    "execution": {
        "label": "Idea into action",
        "weight": 15,
        "question": "Can a decision or design change be traced into real use or verified workflow behavior?",
        "anchors": {
            "0": "Checked absence or out of scope, with recorded reason.",
            "1": "Conceptual proposal or README claim without executable or empirical trace.",
            "2": "Bounded prototype, benchmark task, or worked trace.",
            "3": "Verified workflow or field execution with observed behavior and stated transfer limits.",
            "4": "Sustained or multi-stage execution compared against a realistic operational baseline.",
        },
    },
    "outcomes": {
        "label": "Outcomes and learning",
        "weight": 15,
        "question": "Are results, effort, and failure modes compared against a credible alternative?",
        "anchors": {
            "0": "Checked absence or no outcome comparison recorded.",
            "1": "Self-reported or uncalibrated outcome claim without a matched baseline.",
            "2": "Bounded outcome measurement against a single baseline.",
            "3": "Disaggregated quality and effort comparison, including conditional or negative results.",
            "4": "Matched best-baseline comparison reporting gains, losses, burden, and lessons learned.",
        },
    },
    "evidence": {
        "label": "Strength of evidence",
        "weight": 15,
        "question": "How rigorous and verifiable are the methods, baselines, pinned code, or tests?",
        "anchors": {
            "0": "Unverified assertion or out of scope.",
            "1": "Abstract-level or README-only description without independent verification.",
            "2": "Pinned artifact, benchmark protocol, or observational study with visible limits.",
            "3": "Controlled experiment, preregistered synthesis, or reproducible test suite.",
            "4": "Independent replication, mature-field trial, or audited adversarial/holdout evaluation.",
        },
    },
    "contribution": {
        "label": "Distinct contribution and applicability",
        "weight": 5,
        "question": "Does the source add distinct decision value and a checkable local boundary?",
        "anchors": {
            "0": "Redundant or no distinct applicability check.",
            "1": "General domain relevance without a specific local test.",
            "2": "Identifies a concrete mechanism or risk for a named beneficiary.",
            "3": "Supplies a bounded, testable rule or counterexample not covered by prior lineage.",
            "4": "Changes a routing, governance, or evaluation decision with an observable local check.",
        },
    },
}

NEGATIVE_FINDING_RULE = (
    "Rigorous conditional, null, or negative empirical findings earn full outcomes and "
    "evidence credit when they test collaboration against a credible baseline. Ratings "
    "reflect evidentiary value for decisions, never whether AI or multi-agent collaboration won."
)


def public_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username is not None or parsed.password is not None:
        raise ValueError("a public HTTPS source URL is required")
    return value


def assess(card, *, expected_commit=None):
    if not isinstance(card, dict) or not isinstance(card.get("ratings"), dict):
        raise ValueError("scorecard ratings must be an object")
    if not isinstance(card.get("patterns"), list):
        raise ValueError("scorecard patterns must be a list")
    if not isinstance(card.get("source"), str):
        raise ValueError("scorecard requires a pinned evidence reference")
    ratings = card["ratings"]
    if set(ratings) != set(WEIGHTS):
        raise ValueError("scorecard needs all seven dimensions")
    if not set(card["patterns"]) <= PATTERNS:
        raise ValueError("unrecognized collaboration pattern")
    direction = card.get("finding_direction")
    if direction is not None and direction not in FINDING_DIRECTIONS:
        raise ValueError("unrecognized finding direction")
    points = unresolved = 0
    strongest = []
    highest = 0
    for name, weight in WEIGHTS.items():
        item = ratings[name]
        if item is None:
            unresolved += weight
            continue
        if not isinstance(item, dict):
            raise ValueError(f"invalid rating object for {name}")
        rating = item.get("rating")
        basis = item.get("basis")
        if type(rating) is not int or not 0 <= rating <= 4 or not isinstance(basis, str) or not basis.strip():
            raise ValueError(f"invalid rating or missing evidence basis for {name}")
        points += rating * weight / 4
        if name != "evidence" and rating > 0 and rating >= highest:
            strongest = [name] if rating > highest else strongest + [name]
            highest = rating
    family = card.get("evidence_family")
    revision = card.get("source_revision")
    bound = bool(isinstance(revision, str) and re.fullmatch(r"(?:[0-9a-f]{40}|sha256:[0-9a-f]{64})", revision))
    source = urlsplit(card["source"])
    embedded = re.search(r"/(?:blob|tree|commit)/([0-9a-f]{40})(?:/|$)", source.path)
    upstream = card.get("primary_revision", revision)
    revision_stale = bool(embedded and embedded[1] != revision)
    if expected_commit is not None:
        revision_stale |= not bool(re.fullmatch(r"[0-9a-f]{40}", expected_commit)) or upstream != expected_commit
    if source.username is not None or source.password is not None:
        raise ValueError("a public HTTPS source URL is required")
    cited = source.scheme == "https" and bool(source.hostname)
    attributed = isinstance(family, str) and bool(family.strip())
    result = dict(
        evidence_bound=bool(cited and bound and attributed and not revision_stale),
        evidence_family=family,
        source_revision=revision,
        established=points,
        unresolved=unresolved,
        strongest=strongest,
        strongest_rating=highest or None,
        ratings=ratings,
        source=card["source"],
        patterns=card["patterns"],
    )
    if direction is not None:
        result["finding_direction"] = direction
    if revision_stale:
        result["revision_stale"] = True
    return result


def assess_repository(card, repository):
    commit = repository.get("snapshot_commit")
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("repository scorecard requires a pinned catalog snapshot")
    if "primary_revision" not in card:
        # Historical cards use the upstream artifact itself as their appraisal.
        base = repository.get("url", "").rstrip("/")
        if not base or not card["source"].startswith(base + "/blob/" + commit + "/"):
            raise ValueError("repository appraisal needs its explicit upstream revision")
    result = assess(card, expected_commit=commit)
    base = urlsplit(repository.get("url", ""))
    source = urlsplit(card["source"])
    if base.hostname and source.hostname == base.hostname:
        repo_path = normpath(unquote(base.path)).strip("/").split("/")
        parts = normpath(unquote(source.path)).strip("/").split("/")
        prefix = parts[:len(repo_path)]
        if base.hostname == "github.com":
            prefix = [part.casefold() for part in prefix]
            repo_path = [part.casefold() for part in repo_path]
        route = parts[len(repo_path):]
        if route[:1] == ["-"]:
            route = route[1:]  # GitLab revision URLs.
        if prefix == repo_path and route[:1] in (["blob"], ["tree"], ["commit"]):
            if route[1:2] != [commit] or card.get("source_revision") != commit:
                result.update(evidence_bound=False, revision_stale=True)
    return result


def prepare(rows, cards, *, repositories_by_id=None):
    scored, provisional = [], []
    for row in rows:
        card = cards.get(row["id"])
        if card is None:
            provisional.append(dict(id=row["id"], established=0, unresolved=100, status="missing-scorecard"))
            continue
        score = (assess_repository(card, repositories_by_id[row["id"]])
                 if repositories_by_id is not None else assess(card))
        if not isinstance(card["source"], str) or not card["source"].strip():
            raise ValueError("scorecard requires a pinned evidence reference")
        if score["unresolved"] or not score["evidence_bound"]:
            provisional.append(dict(id=row["id"], status="partial-scorecard" if score["evidence_bound"] else "unbound-source", **score))
            continue
        key = (-score["established"], *(-score["ratings"][k]["rating"]
                                       for k in ("evidence", "outcomes", "contribution")))
        scored.append(dict(row, priority_key=key, rubric_score=score))
    scored.sort(key=lambda row: (row["priority_key"], row["id"]))
    prior_key = None
    for position, row in enumerate(scored, 1):
        if row["priority_key"] != prior_key:
            group = position
            prior_key = row["priority_key"]
        row["appraisal_priority_rank"] = group
    return scored, provisional


def load_cards(docs, edition_date):
    path = Path(docs) / "staletoast-scorecards" / (edition_date + ".json")
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["method"] != METHOD or data["edition_date"] != edition_date:
        raise ValueError("scorecard method or date mismatch")
    cards = {card["id"]: card for card in data["cards"]}
    if len(cards) != len(data["cards"]):
        raise ValueError("duplicate scorecard identity")
    return cards
