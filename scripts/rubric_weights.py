"""Propose repository-rubric weights from graded research, offline.

Default is a dry run that prints the proposal next to the current weights. --write
records it in docs/staletoast-rubric-weights.json and re-renders the change log. At most
one proposal is open: writing replaces an earlier unapproved one and says so. Published and
approved versions are never edited. It never touches collaboration_rubric.py: weights go
live only through an approved version.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))

import build_catalogs  # noqa: E402
import collaboration_rubric as repo_rubric  # noqa: E402
import research_rubric  # noqa: E402
import rubric_evolution as evolution  # noqa: E402


def build_entry(root, on, number):
    docs = Path(root) / "docs"
    mapping = evolution.load_mapping(docs)
    graded = research_rubric.rank(build_catalogs.research_catalog(docs))
    weights, detail = evolution.propose(graded, mapping)
    return dict(
        version=f"v{number}-proposed-{on}", status="proposed", date=on, method=repo_rubric.METHOD + "+research",
        summary="Weights blended between the published v1 numbers and each dimension's share of graded research evidence.",
        weights=weights, detail=detail, approval=None,
        inputs=dict(research_method=research_rubric.METHOD, graded_records=len(graded), blend=mapping["blend"]),
    ), mapping


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", required=True, help="operator-supplied local date, YYYY-MM-DD")
    parser.add_argument("--root", default=str(ROOT))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    if date.fromisoformat(args.date).isoformat() != args.date:
        raise SystemExit("--date must be YYYY-MM-DD")
    docs = Path(args.root) / "docs"
    path = docs / evolution.WEIGHTS_FILE
    doc = json.loads(path.read_text(encoding="utf-8"))
    live = [v for v in doc["versions"] if v["status"] in ("published", "approved")]
    entry, mapping = build_entry(args.root, args.date, len(live) + 1)
    print(f"{'dimension':<14}{'current':>8}{'proposed':>9}{'research share':>16}")
    for name, detail in entry["detail"].items():
        share = detail["research_share"]
        print(f"{name:<14}{detail['current']:>8}{detail['proposed']:>9}{'n/a' if share is None else format(share, '.0%'):>16}")
    if not args.write:
        print("dry run, nothing written")
        return 0
    if doc["versions"][-1]["status"] == "proposed":
        print("replacing open proposal", doc["versions"][-1]["version"])
        doc["versions"][-1] = entry
    else:
        doc["versions"].append(entry)
    problems = evolution.validate(doc, mapping)
    if problems:
        raise SystemExit("refused: " + "; ".join(problems))
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (docs / evolution.CHANGELOG_FILE).write_text(evolution.render_changelog(doc), encoding="utf-8")
    print("wrote", path.name, "and", evolution.CHANGELOG_FILE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
