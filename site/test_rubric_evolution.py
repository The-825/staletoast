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

    def test_unappraised_record_is_not_graded(self):
        rows = [row("a", appraisal_state="automated-screen", directness=None)]
        self.assertEqual(rr.rank(rows), [])

    def test_negative_result_scores_like_a_positive_one(self):
        positive = row("a", finding="Access to AI raised output.")
        negative = row("a", finding="Access to AI did not change output.")
        self.assertEqual(rr.rank([positive])[0]["points"], rr.rank([negative])[0]["points"])

    def test_model_only_experiments_stop_at_benchmark_level(self):
        item = row("a", design="Conference dynamic-team benchmark experiments", horizon="technical")
        self.assertEqual(rr.rank([item])[0]["ratings"]["design"]["rating"], 2)

    def test_technical_horizon_keeps_credit_when_people_took_part(self):
        item = row("a", design="preregistered controlled simulation with 240 participants", horizon="technical")
        self.assertEqual(rr.rank([item])[0]["ratings"]["design"]["rating"], 4)

    def test_pretrial_is_not_a_trial(self):
        self.assertEqual(rr.design_rating(row("a", design="Journal pretrial study"))[0], 2)

    def test_missing_or_unrecognized_inputs_leave_the_record_unranked(self):
        for field, value in (("design", ""), ("design", "Study design not appraised"), ("horizon", None),
                             ("horizon", "unheard-of"), ("directness", None), ("review_depth", "unknown")):
            self.assertEqual(rr.rank([row("a", **{field: value})]), [], (field, value))

    def test_record_with_no_claims_gets_no_corroboration(self):
        self.assertEqual(rr.rank([row("a", claims=[])])[0]["ratings"]["corroboration"]["rating"], 0)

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

    def test_round_to_sums_to_total(self):
        out = evolution._round_to(95, {"a": 31.4, "b": 31.3, "c": 32.3})
        self.assertEqual(sum(out.values()), 95)

    def test_validate_requires_complete_approval_record(self):
        bad = deepcopy(self.doc)
        bad["versions"].append(dict(bad["versions"][0], version="v2", status="approved", approval=dict(by="x")))
        self.assertTrue(any("by, date and source" in p for p in evolution.validate(bad, self.mapping)))

    def test_validate_rejects_negative_or_fractional_weights(self):
        bad = deepcopy(self.doc)
        bad["versions"][0]["weights"]["direction"] = 15.5
        self.assertTrue(any("non-negative integers" in p for p in evolution.validate(bad, self.mapping)))

    def test_proposed_version_cannot_carry_approval(self):
        bad = deepcopy(self.doc)
        bad["versions"].append(dict(bad["versions"][0], version="v2", status="proposed",
                                    approval=dict(by="x", date="2026-12-03", source="y")))
        self.assertTrue(any("still proposed" in p for p in evolution.validate(bad, self.mapping)))


class WeightsScriptTests(unittest.TestCase):
    def run_main(self, root, *extra):
        import contextlib
        import io
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        import rubric_weights
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rubric_weights.main(["--root", str(root), "--date", "2026-12-03", *extra])
        return out.getvalue()

    def make_root(self, tmp):
        import shutil
        shutil.copytree(DOCS, Path(tmp) / "docs", ignore=shutil.ignore_patterns("staletoast-scout-*", "staletoast-chart-history"))
        path = Path(tmp) / "docs" / evolution.WEIGHTS_FILE
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["versions"].append(dict(doc["versions"][-1], version="v3-proposed-2026-12-03", status="proposed", approval=None))
        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return Path(tmp)

    def test_dry_run_writes_nothing_and_write_replaces_only_an_open_proposal(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            root = self.make_root(tmp)
            path = root / "docs" / evolution.WEIGHTS_FILE
            before = path.read_bytes()
            self.assertIn("dry run", self.run_main(root))
            self.assertEqual(path.read_bytes(), before)
            first = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual([v["status"] for v in first["versions"]], ["published", "approved", "proposed"])
            self.assertIn("replacing open proposal", self.run_main(root, "--write"))
            again = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(again["versions"][:2], first["versions"][:2])
            self.assertEqual(len(again["versions"]), 3)


if __name__ == "__main__":
    unittest.main()
