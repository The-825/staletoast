import json
import unittest
from copy import deepcopy
from pathlib import Path

import build_catalogs
import collaboration_rubric as repo_rubric
import research_rubric as rr
import rubric_evolution as evolution

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def row(identity, **overrides):
    base = dict(
        id=identity, title="Synthetic study", family=f"FAM-{identity}", claims=["CI-001"],
        design="Journal preregistered randomized field experiment", levelEvidence="",
        directness="D3 target-like", horizon="longitudinal", review_depth="selected-full-text",
        appraisal_state="source-screened",
    )
    base.update(overrides)
    return base


class ResearchRubricTests(unittest.TestCase):
    def test_weights_total_100(self):
        self.assertEqual(sum(rr.WEIGHTS.values()), 100)

    def test_design_tiers(self):
        self.assertEqual(rr.design_rating(row("a"))[0], 4)
        self.assertEqual(rr.design_rating(row("a", design="Conference user study"))[0], 3)
        self.assertEqual(rr.design_rating(row("a", design="Pinned arXiv v2, human evaluation"))[0], 2)
        self.assertEqual(rr.design_rating(row("a", design="Proceedings entry"))[0], 1)
        self.assertEqual(rr.design_rating(row("a", design="Study design not appraised"))[0], 0)

    def test_unappraised_record_is_not_graded(self):
        rows = [row("a", appraisal_state="automated-screen", directness=None)]
        self.assertEqual(rr.rank(rows), [])

    def test_negative_result_scores_like_a_positive_one(self):
        # Direction of the finding is not an input, so the rule holds by construction.
        self.assertNotIn("finding", json.dumps(rr.DIMENSIONS))
        self.assertIn("null or negative", rr.NEGATIVE_FINDING_RULE)

    def test_full_marks_and_ranking_ties(self):
        support_rows = [row(str(i), family=f"F{i}") for i in range(20)]
        ranked = rr.rank(support_rows)
        self.assertEqual(ranked[0]["points"], 100.0)
        self.assertEqual({item["rank_group"] for item in ranked}, {1})
        self.assertEqual([item["id"] for item in ranked], sorted(item["id"] for item in ranked))

    def test_corroboration_uses_least_supported_claim(self):
        rows = [row("a", claims=["CI-001", "CI-002"])] + [row(f"f{i}", family=f"F{i}", claims=["CI-001"]) for i in range(20)]
        item = rr.rank(rows)[-1]
        self.assertEqual(item["id"], "a")
        self.assertEqual(item["ratings"]["corroboration"]["rating"], 0)

    def test_higher_design_ranks_first(self):
        weak = row("w", design="Proceedings entry")
        strong = row("s")
        self.assertEqual([x["id"] for x in rr.rank([weak, strong])], ["s", "w"])


class EvolutionTests(unittest.TestCase):
    def setUp(self):
        self.mapping = evolution.load_mapping(DOCS)
        self.doc = json.loads((DOCS / evolution.WEIGHTS_FILE).read_text(encoding="utf-8"))

    def test_every_catalog_claim_is_mapped(self):
        claims = {c["id"] for c in build_catalogs.claim_catalog()}
        self.assertEqual(claims, set(self.mapping["claims"]))

    def test_proposal_sums_to_100_and_keeps_fixed_dimension(self):
        graded = rr.rank(build_catalogs.research_catalog(DOCS))
        weights, detail = evolution.propose(graded, self.mapping)
        self.assertEqual(sum(weights.values()), 100)
        self.assertEqual(weights["contribution"], 5)
        self.assertEqual(set(weights), set(repo_rubric.WEIGHTS))
        self.assertTrue(all(detail[k]["top_records"] for k in weights if k != "contribution"))

    def test_proposal_moves_toward_the_research(self):
        graded = [dict(id="x", points=100.0, claims=["CI-001"])]
        weights, _ = evolution.propose(graded, self.mapping)
        self.assertGreater(weights["outcomes"], repo_rubric.WEIGHTS["outcomes"])

    def test_committed_file_is_valid_and_matches_live_weights(self):
        self.assertEqual(evolution.validate(self.doc, self.mapping), [])

    def test_committed_changelog_matches_the_data(self):
        text = (DOCS / evolution.CHANGELOG_FILE).read_text(encoding="utf-8")
        self.assertEqual(text, evolution.render_changelog(self.doc))

    def test_validate_rejects_drift_and_unapproved_live_versions(self):
        bad = deepcopy(self.doc)
        bad["versions"][0]["weights"]["direction"] += 1
        self.assertTrue(evolution.validate(bad, self.mapping))
        bad = deepcopy(self.doc)
        bad["versions"].append(dict(bad["versions"][0], version="v2", status="approved", approval=None))
        self.assertTrue(any("approval record" in p for p in evolution.validate(bad, self.mapping)))

    def test_proposed_version_cannot_carry_approval(self):
        bad = deepcopy(self.doc)
        bad["versions"].append(dict(bad["versions"][0], version="v2", status="proposed",
                                    approval=dict(by="x", date="2026-12-03", source="y")))
        self.assertTrue(any("still proposed" in p for p in evolution.validate(bad, self.mapping)))


if __name__ == "__main__":
    unittest.main()
