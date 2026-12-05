"""Compare source-backed claim appraisals with the dated StaleToast baseline."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from collaboration_rubric import WEIGHTS, load_cards

ROOT = Path(__file__).resolve().parents[1]
DEPTH = {
    "discovery": ("Discovery only", 1),
    "inspected": ("Implementation or methods inspected", 2),
    "reported": ("Source reports an observed outcome", 3),
    "reproduced": ("Independent reproduction", 4),
}
STATES = {
    "supported": "Supported within stated limits",
    "checked_absent": "Checked and absent",
    "unknown": "Unknown",
    "outside_scope": "Outside this claim",
}
CHART = {"repository": "repositories", "research": "research"}


def score_claim(row):
    """Return the bounded dimension rating, never an imputed whole-record score."""
    identity = row["id"]
    state = row["claim_state"]
    depth = row["depth"]
    dimension = row["dimension"]
    if state not in STATES or depth not in DEPTH or dimension not in WEIGHTS:
        raise ValueError(f"{identity}: unknown claim state, evidence depth, or dimension")
    rating = row.get("proposed_rating")
    if state in ("unknown", "outside_scope"):
        if rating is not None:
            raise ValueError(f"{identity}: unassessed dimensions cannot receive points")
        return None
    if rating is None and state == "supported":
        return None
    if type(rating) is not int or rating not in range(5):
        raise ValueError(f"{identity}: rating must be an integer from zero to four")
    if (state == "checked_absent") != (rating == 0):
        raise ValueError(f"{identity}: only verified absence earns zero")
    bounded = min(rating, DEPTH[depth][1])
    outcome = row.get("outcome_evidence")
    comparator = row.get("comparator_evidence")
    if bounded >= 3 and not (isinstance(outcome, str) and outcome.strip()):
        bounded = 2
    if bounded == 4 and not (isinstance(comparator, str) and comparator.strip()):
        bounded = 3
    return bounded


def text_field(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{row.get('id')}: missing {key}")
    return value


def compare(row, editions, scorecards):
    for key in ("id", "title", "category", "why", "claim", "limit", "next", "sample",
                "locator", "source", "reviewed_revision", "previous_depth", "depth"):
        text_field(row, key)
    source = urlsplit(row["source"])
    if (source.scheme != "https" or not source.hostname or source.username
            or source.password or any(c.isspace() for c in row["source"])):
        raise ValueError(f"{row['id']}: expected a public HTTPS source")
    pin = row["reviewed_revision"]
    segments = source.path.split("/")
    if pin not in segments:
        raise ValueError(f"{row['id']}: source URL must identify the reviewed revision")
    if source.hostname == "github.com" and not (
        len(segments) > 5 and segments[3:5] == ["blob", pin]
        and re.fullmatch(r"[0-9a-f]{40}", pin)
    ):
        raise ValueError(f"{row['id']}: use a commit-pinned source file")
    if source.hostname == "arxiv.org" and not re.fullmatch(r"[0-9]{4}\.[0-9]{4,5}v[1-9][0-9]*", pin):
        raise ValueError(f"{row['id']}: use a versioned paper")
    if row["previous_depth"] not in DEPTH or row["category"] not in CHART:
        raise ValueError(f"{row['id']}: unknown depth or category")
    if row["sample"] not in ("calibration", "holdout"):
        raise ValueError(f"{row['id']}: invalid sample")
    if row["sample"] == "holdout":
        text_field(row, "expectation")
    current = row["current_revision"]
    freshness = "Current revision unverified"
    if current is not None:
        text_field(row, "current_revision")
        freshness = ("Reviewed revision matches the checked target" if current == row["reviewed_revision"]
                     else "Source revision changed. Recheck this claim")
    rating = score_claim(row)
    prior = scorecards.get(row["id"], {}).get("ratings", {}).get(row["dimension"])
    previous_rating = prior["rating"] if prior is not None else None
    return dict(rating=rating, points=None if rating is None else rating * WEIGHTS[row["dimension"]] / 4,
                previous_rating=previous_rating, freshness=freshness,
                position=editions.get((row["category"], row["id"])))


def render(root):
    docs = root / "docs"
    histories = sorted((docs / "staletoast-chart-history").glob("????-??-??.json"))
    if not histories:
        raise ValueError("missing frozen chart history")
    edition = json.loads(histories[-1].read_text(encoding="utf-8"))
    edition_date = date.fromisoformat(edition["edition_date"]).isoformat()
    if histories[-1].stem != edition_date:
        raise ValueError("frozen chart date mismatch")
    positions = {(category, r["id"]): r["position"] for category, key in CHART.items()
                 for r in edition["charts"][key]["entries"]}
    cards = load_cards(docs, edition_date)
    records = json.loads((docs / "staletoast-claim-reviews.json").read_text(encoding="utf-8"))
    if len({(r["category"], r["id"], r["dimension"]) for r in records}) != len(records):
        raise ValueError("duplicate record and dimension")
    sections = []
    changes = 0
    for row in records:
        result = compare(row, positions, cards)
        dimension = row["dimension"]
        before, after = row["previous_depth"], row["depth"]
        changes += before != after
        position = result["position"]
        prior = result["previous_rating"]
        rating = result["rating"]
        baseline = "No dated dimension rating" if prior is None else f"{prior}/4"
        supported = STATES[row["claim_state"]]
        if rating is not None:
            supported += f". {rating}/4, {result['points']:g} of {WEIGHTS[dimension]} dimension points"
        scope = "Calibration example" if row["sample"] == "calibration" else "Held-out example"
        fields = [
            ("Why should I look at this?", row["why"]), ("What can I rely on today?", row["claim"]),
            ("Limits", row["limit"]), ("Next check", row["next"]),
            ("Evidence reviewed", f"{DEPTH[before][0]} to {DEPTH[after][0]}"),
            ("Revision check", result["freshness"]),
            (f"{dimension.title()} rating", f"Prior: {baseline}. Trial: {supported}."),
            ("Frozen chart", f"Position {position}" if position is not None else "No recorded position"),
        ]
        if row["sample"] == "holdout":
            fields.append(("Expectation recorded before review", row["expectation"]))
        for key, label in (("outcome_evidence", "Outcome evidence"), ("comparator_evidence", "Comparison")):
            if row.get(key):
                fields.append((label, row[key]))
        body = "".join(f"<dt>{escape(k)}</dt><dd>{escape(v)}</dd>" for k, v in fields)
        sections.append(f'<article id="{escape(row["category"])}-{escape(row["id"])}-{escape(dimension)}"><p>{scope} | {escape(row["category"])}</p>'
                        f'<h2>{escape(row["id"])}: {escape(row["title"])}</h2><dl>{body}</dl>'
                        f'<p><a href="{escape(row["source"])}">{escape(row["locator"])}</a></p>'
                        f'<p>Reviewed revision: <code>{escape(row["reviewed_revision"])}</code></p></article>')
    header = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
              '<meta name="viewport" content="width=device-width,initial-scale=1">'
              '<title>Claim evidence review | StaleToast</title><link rel="stylesheet" href="app.css"><script src="analytics.js?v=20261205-2"></script></head>'
              '<body class="trail-bg"><a class="skip" href="#main">Skip to content</a>'
              '<header><div class="nav"><a class="brand" href="index.html">Stale<span>Toast</span></a>'
              '<nav aria-label="Primary"><a href="index.html">Home</a><a href="research.html">Research</a>'
              '<a href="repositories.html">Repositories</a><a href="charts.html">Hot 100</a>'
              '<a href="methodology.html">How to read</a><a href="https://the-825.github.io/breadcrumbs/">Breadcrumbs</a>'
              '<a href="https://the825.co/">The 825</a></nav></div></header><main id="main">'
              '<section class="catalog-head"><h1>Claim evidence review</h1>'
              f'<p>{changes} of {len(records)} reviewed claims changed evidence depth. '
              f'Chart positions and prior ratings refer to {edition_date}. '
              'The trial scores one dimension at a time. Missing evidence leaves the rating open. '
              'Published chart positions and weights stay separate.</p></section>')
    return header + '<section class="method-grid">' + "\n".join(sections) + '</section></main><footer><p>We use Google Analytics to count page views.</p></footer></body></html>\n'


def generate(root, check):
    data = render(root).encode("utf-8")
    output = root / "site" / "evidence-review.html"
    if check:
        if not output.exists() or output.read_bytes().replace(b"\r\n", b"\n") != data:
            raise ValueError("stale evidence-review.html; run site/evidence_review.py")
    else:
        output.write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        generate(ROOT, args.check)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"{exc}\n")
