"""Regression checks for the claim-level review and its generated companion."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collaboration_rubric import WEIGHTS
from evidence_review import compare, generate, score_claim


def record(**overrides):
    row = dict(id="EX-1", title="Example", category="repository", dimension="execution",
               previous_depth="discovery", depth="inspected", sample="calibration",
               claim_state="supported", proposed_rating=4, claim="A source-backed claim.",
               why="Check implementation.", limit="No measured outcomes.", next="Run a trial.",
               source="https://example.org/revisions/v1", locator="Method, section two",
               reviewed_revision="v1", current_revision="v2")
    return {**row, **overrides}


class EvidenceReviewTest(unittest.TestCase):
    def test_source_depth_and_outcome_bounds(self):
        for depth, extras, expected in [
            ("discovery", {}, 1), ("inspected", {}, 2),
            ("reported", {}, 2), ("reported", {"outcome_evidence": "Measured outcome"}, 3),
            ("reported", {"outcome_evidence": "Trial", "comparator_evidence": "Control"}, 3),
            ("reproduced", {"outcome_evidence": "Rerun", "comparator_evidence": "Control"}, 4),
        ]:
            with self.subTest(depth=depth, expected=expected):
                self.assertEqual(score_claim(record(depth=depth, **extras)), expected)

    def test_missing_evidence_is_distinct_from_verified_absence(self):
        self.assertIsNone(score_claim(record(proposed_rating=None)))
        for state in ("outside_scope", "unknown"):
            self.assertIsNone(score_claim(record(claim_state=state, proposed_rating=None)))
            with self.assertRaises(ValueError):
                score_claim(record(claim_state=state, proposed_rating=0))
        self.assertEqual(score_claim(record(claim_state="checked_absent", proposed_rating=0)), 0)
        with self.assertRaises(ValueError):
            score_claim(record(proposed_rating=False))

    def test_previous_rating_and_position_are_independent(self):
        row = record()
        positions = {("repository", "EX-1"): 17}
        card = {"EX-1": {"ratings": {"execution": {"rating": 1}}}}
        result = compare(row, positions, card)
        self.assertEqual(result["position"], 17)
        self.assertEqual(result["previous_rating"], 1)
        self.assertEqual(result["rating"], 2)
        self.assertEqual(result["points"], WEIGHTS["execution"] * 2 / 4)
        self.assertIn("Recheck", result["freshness"])
        self.assertIsNone(compare(row, {}, {})["previous_rating"])
        self.assertIsNone(compare(record(category="research"), positions, {})["position"])
        self.assertIn("unverified", compare(record(current_revision=None), {}, {})["freshness"])

    def test_invalid_source_and_missing_holdout_expectation(self):
        for row in (record(source="javascript:alert(1)"), record(source="https://example.org/main"),
                    record(source="https://github.com/owner/repo/blob/v1/script.py"), record(sample="holdout")):
            with self.subTest(row=row), self.assertRaises(ValueError):
                compare(row, {}, {})

    def test_artifact_freshness_and_escaping(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            docs = root / "docs"
            history = docs / "staletoast-chart-history"
            history.mkdir(parents=True)
            (root / "site").mkdir()
            (history / "2026-11-29.json").write_text(json.dumps({
                "edition_date": "2026-11-29",
                "charts": {"repositories": {"entries": [{"id": "EX-1", "position": 17}]},
                           "research": {"entries": []}},
            }), encoding="utf-8")
            data = docs / "staletoast-claim-reviews.json"
            data.write_text(json.dumps([record(title='<script>"&')]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale"):
                generate(root, True)
            generate(root, False)
            generate(root, True)
            html = (root / "site" / "evidence-review.html").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;&quot;&amp;", html)
            self.assertIn("Position 17", html)
            self.assertIn("No dated dimension rating", html)
            data.write_text(json.dumps([record(title="Revised")]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale"):
                generate(root, True)


if __name__ == "__main__":
    unittest.main()
