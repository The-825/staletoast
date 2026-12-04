"""Research rating system for the research Hot 100 (research-evidence-v1).

The repository rubric (collaboration_rubric.py) asks how well a system supports people
and agents working together. This one asks how much a study should move what we believe
about that question. It grades only what the catalog already records: study design,
directness, observed horizon, how closely we read the source, and how many independent
source families bear on the same claims. It reads no new evidence. A record with no
recorded design, directness, horizon or read depth, or one the tables below do not
recognize, stays unranked, so unknown is never scored as zero.
"""
from __future__ import annotations

import re

METHOD = "research-evidence-v1"

DIMENSIONS = {
    "design": {
        "label": "Study design",
        "weight": 30,
        "question": "How well does the design isolate what happened when people and AI worked together?",
        "anchors": {
            "1": "Framework, model, position or proceedings entry without a described comparison.",
            "2": "Descriptive, interview, survey, benchmark or observational study. Model-only experiments with technical-only measurement stop here.",
            "3": "Controlled experiment, user study or deployment study with people in the comparison.",
            "4": "Randomized, preregistered, staggered-rollout or pooled (meta-analysis) design.",
        },
    },
    "directness": {
        "label": "Directness to people and agents working together",
        "weight": 25,
        "question": "Does the study observe the target setting, or something near it?",
        "anchors": {
            "1": "Conceptual: argues about the setting without observing it.",
            "2": "Analog: a nearby human-machine setting.",
            "3": "Adjacent: people and AI working on real tasks, but not the target workflow.",
            "4": "Target-like: people and AI agents on the workflows this chart is about.",
        },
    },
    "horizon": {
        "label": "Observed horizon",
        "weight": 15,
        "question": "How long and how often was the work observed?",
        "anchors": {
            "0": "Not observed.",
            "1": "A single task, or technical-only measurement.",
            "2": "A short sequence or a retrospective look.",
            "3": "Repeated use.",
            "4": "Longitudinal follow-up.",
        },
    },
    "depth": {
        "label": "How closely we read it",
        "weight": 15,
        "question": "Did we read the method, or only the abstract?",
        "anchors": {
            "1": "Abstract only.",
            "2": "Structure screened, or carried over from an earlier screen.",
            "4": "Selected full-text read with page or table references.",
        },
    },
    "corroboration": {
        "label": "Independent corroboration",
        "weight": 15,
        "question": "How many other source families are appraised against the study's least-supported claim?",
        "anchors": {
            "0": "No other family.",
            "1": "One or two other families.",
            "2": "Three to seven other families.",
            "3": "Eight to seventeen other families.",
            "4": "Eighteen or more other families.",
        },
    },
}
WEIGHTS = {key: meta["weight"] for key, meta in DIMENSIONS.items()}

NEGATIVE_FINDING_RULE = (
    "Design and corroboration credit a study's rigor, never the direction of its result. "
    "A rigorous null or negative finding scores the same as a rigorous positive one."
)

_DESIGN_TIERS = (
    (4, "randomized, preregistered, staggered or pooled",
     re.compile(r"randomi[sz]ed|preregistered|meta-analysis|systematic review|field experiment|staggered")),
    (3, "controlled experiment, user study or deployment",
     re.compile(r"experiment|user study|field study|deployment|\btrial|longitudinal")),
    (2, "descriptive, interview, survey, benchmark or observational",
     re.compile(r"\bstudy\b|interview|survey|observational|human evaluation|mixed-method|benchmark|empirical|case study|comparison")),
)
_DIRECTNESS = {"D0": 1, "D1": 2, "D2": 3, "D3": 4}
_HORIZON = {"not observed": 0, "single": 1, "technical": 1, "short sequence": 2, "retrospective": 2,
            "repeated": 3, "longitudinal": 4}
_DEPTH = {"abstract-only": 1, "screened-structural": 2, "prior-screened-candidate": 2, "selected-full-text": 4}
_HUMAN_SIGNAL = re.compile(r"participant|crowdworker|crowd worker|user study|human evaluation|employee|\bworkers\b|\bpeople\b|interview")
_CORROBORATION_FLOOR = ((18, 4), (8, 3), (3, 2), (1, 1))


def design_rating(row):
    text = f"{row.get('design') or ''} {row.get('levelEvidence') or ''}".lower()
    for rating, label, pattern in _DESIGN_TIERS:
        if pattern.search(text):
            if rating > 2 and row.get("horizon") == "technical" and not _HUMAN_SIGNAL.search(text):
                # Model-only experiments do not isolate how people and AI worked together.
                rating, label = 2, "a model-only technical experiment, capped at benchmark level"
            return rating, f"Recorded design '{row['design']}' reads as {label}."
    return 1, f"Recorded design '{row['design']}' names no comparison."


def corroboration_rating(count):
    for floor, rating in _CORROBORATION_FLOOR:
        if count >= floor:
            return rating
    return 0


def family_support(rows):
    """Map each claim to the set of source families appraised against it."""
    support = {}
    for row in rows:
        if row.get("appraisal_state") == "automated-screen":
            continue
        for claim in row.get("claims", []):
            support.setdefault(claim, set()).add(row["family"])
    return support


def grade(row, support):
    """Grade one catalog research row. Returns None for an unappraised record."""
    design = (row.get("design") or "").strip().lower()
    if (row.get("appraisal_state") == "automated-screen" or not design or design == "study design not appraised"
            or (row.get("directness") or "")[:2] not in _DIRECTNESS
            or row.get("horizon") not in _HORIZON or row.get("review_depth") not in _DEPTH):
        return None
    design, design_basis = design_rating(row)
    # The least-supported claim sets the ceiling: a study is only as corroborated as its thinnest claim.
    counts = [len(support.get(claim, set()) - {row["family"]}) for claim in row.get("claims", [])]
    others = min(counts) if counts else 0
    ratings = {
        "design": dict(rating=design, basis=design_basis),
        "directness": dict(rating=_DIRECTNESS[row["directness"][:2]],
                           basis=f"Recorded directness: {row['directness']}."),
        "horizon": dict(rating=_HORIZON[row["horizon"]],
                        basis=f"Recorded horizon: {row['horizon']}."),
        "depth": dict(rating=_DEPTH[row["review_depth"]],
                      basis=f"Recorded read depth: {row['review_depth']}."),
        "corroboration": dict(rating=corroboration_rating(others),
                              basis=f"{others} other source families are appraised against its least-supported claim."),
    }
    points = sum(WEIGHTS[key] * item["rating"] / 4 for key, item in ratings.items())
    return dict(id=row["id"], title=row["title"], family=row["family"], claims=row.get("claims", []),
                ratings=ratings, points=points)


def rank(rows):
    """Grade and rank every appraised research row, highest points first.

    Ties on points break on design, directness, depth, then the stable source ID. Equal
    values share a rank group so a display tie is never read as a quality difference.
    """
    support = family_support(rows)
    graded = [g for g in (grade(row, support) for row in rows) if g]

    def key(item):
        return (-item["points"], *(-item["ratings"][k]["rating"] for k in ("design", "directness", "depth")))

    graded.sort(key=lambda item: (key(item), item["id"]))
    prior, group = None, 0
    for position, item in enumerate(graded, 1):
        if key(item) != prior:
            group, prior = position, key(item)
        item["rank_group"] = group
    return graded
