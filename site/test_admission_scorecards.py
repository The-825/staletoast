import json
from pathlib import Path
import tempfile
import unittest

import admission_scorecards as admissions
from collaboration_rubric import WEIGHTS, prepare


class AdmissionCoverageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.docs = Path(tmp.name)
        self.folder = self.docs / "staletoast-scorecards" / "admissions"
        self.folder.mkdir(parents=True)
        history = self.docs / "staletoast-chart-history"
        history.mkdir()
        empty = {"entries": [], "off_chart_ids": []}
        (history / "2026-11-23.json").write_text(json.dumps({"charts": {"research": empty, "repositories": empty}}))
        self.ledger = self.docs / "collaborative-intelligence-research-ledger.md"
        self.ledger.write_text("## Source ledger\n|C-101| reviewed source | b | c | d | e |\n")
        (self.docs / "collaborative-intelligence-source-appraisals.md").write_text("|C-101| appraisal | b | c | d | e | f |\n")
        (self.docs / "collaborative-intelligence-repository-landscape.json").write_text('{"repositories":[]}')
        self.rows = {"research": [{"id": "C-101"}, {"id": "C-102", "automated_screen": True}], "repositories": []}
        self.card = dict(anchor_revision=admissions.ANCHOR_REVISION, id="C-101", effective_from="2026-11-30", patterns=[], source="https://example.org/study",
                         source_revision="a" * 40, evidence_family="study", ratings=dict.fromkeys(WEIGHTS),
                         appraisal_sha256=admissions.evidence_digests(self.docs)["C-101"])
        self.card["ratings"]["authority"] = {"rating": 0, "basis": "Participant approval was excluded by design."}

    def put(self):
        (self.folder / "C-101.json").write_text(json.dumps(self.card))

    def test_missing_partial_zero_and_carry_forward(self):
        with self.assertRaisesRegex(ValueError, "C-101"):
            admissions.check_admissions(self.docs, self.rows)
        self.put()
        admissions.check_admissions(self.docs, self.rows)
        self.assertFalse(admissions.admission_cards(self.docs, "2026-11-23", self.rows))
        cards = admissions.cards_for_edition(self.docs, "2026-12-07", self.rows)
        ranked, pending = prepare(self.rows["research"][:1], cards)
        self.assertEqual(ranked, [])
        self.assertEqual((pending[0]["established"], pending[0]["unresolved"]), (0, 85))
        self.assertEqual(pending[0]["status"], "partial-scorecard")
        self.assertEqual(prepare(self.rows["research"][:1], {})[1][0]["status"], "missing-scorecard")

    def test_changed_evidence_and_empty_cards_fail(self):
        self.card["ratings"]["authority"] = None
        self.put()
        with self.assertRaisesRegex(ValueError, "source-bound dimension"):
            admissions.check_admissions(self.docs, self.rows)
        self.ledger.write_text("## Source ledger\n|C-101| revised source | b | c | d | e |\n")
        with self.assertRaisesRegex(ValueError, "appraisal changed"):
            admissions.check_admissions(self.docs, self.rows)

    def test_source_credentials_and_late_card(self):
        self.card["source"] = "https://user@example.org/paper"
        self.put()
        with self.assertRaisesRegex(ValueError, "public HTTPS"):
            admissions.check_admissions(self.docs, self.rows)
        chart = {"entries": [{"id": str(i)} for i in range(100)], "provisional": [
            {"id": "C-101", "status": "missing-scorecard"}]}
        old = {"entries": [], "off_chart_ids": []}
        with self.assertRaisesRegex(ValueError, "C-101"):
            admissions.check_edition({"charts": {"research": chart}}, {"charts": {"research": old}})

    def test_padding_and_dated_override(self):
        self.put()
        self.ledger.write_text(self.ledger.read_text().replace("|C-101|", "| C-101 |"))
        admissions.check_admissions(self.docs, self.rows)
        self.card["effective_from"] = "2026-12-07"
        self.put()
        from collaboration_rubric import METHOD
        override = {"method": METHOD, "edition_date": "2026-11-30", "cards": [self.card]}
        (self.folder.parent / "2026-11-30.json").write_text(json.dumps(override))
        with self.assertRaisesRegex(ValueError, "missing admission scorecard"):
            admissions.cards_for_edition(self.docs, "2026-11-30", self.rows)
        self.card["source"] = "http://user@example.org"
        self.put()
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            admissions.admission_cards(self.docs, "2026-12-07", self.rows)

    def test_anchor_revision_required(self):
        self.card.pop("anchor_revision")
        self.put()
        with self.assertRaisesRegex(ValueError, "rubric anchors"):
            admissions.check_admissions(self.docs, self.rows)

    def test_distinct_appraisal_and_upstream_revisions(self):
        from collaboration_rubric import assess
        self.card["primary_revision"] = "b" * 40
        self.assertTrue(assess(self.card, expected_commit="b" * 40)["evidence_bound"])
        self.assertFalse(assess(self.card, expected_commit="c" * 40)["evidence_bound"])
        self.card["source_revision"] = "sha256:" + "a" * 64
        self.assertFalse(assess(self.card, expected_commit="c" * 40)["evidence_bound"])
        self.assertTrue(assess(self.card, expected_commit="b" * 40)["evidence_bound"])

    def test_repository_pins_at_intake_and_preview(self):
        from collaboration_rubric import assess_repository
        commit = "c" * 40
        repo = {"id": "R-101", "url": "https://github.com/example/project", "snapshot_commit": commit}
        path = self.docs / "collaborative-intelligence-repository-landscape.json"
        path.write_text(json.dumps({"repositories": [repo]}))
        self.rows["research"] = []
        self.rows["repositories"] = [{"id": repo["id"], "review_depth": "readme-screened"}]
        card = dict(self.card, id=repo["id"], primary_revision=commit,
                    appraisal_sha256=admissions.evidence_digests(self.docs)[repo["id"]])
        card_path = self.folder / "R-101.json"
        for revision in ("a" * 40, "sha256:" + "a" * 64):
            for wrong in (None, "b" * 40):
                bad = dict(card, source_revision=revision, primary_revision=wrong)
                if wrong is None:
                    del bad["primary_revision"]
                card_path.write_text(json.dumps(bad))
                with self.assertRaises(ValueError):
                    admissions.check_admissions(self.docs, self.rows)
                with self.assertRaises(ValueError):
                    admissions.cards_for_edition(self.docs, "2026-11-30", self.rows)
            card_path.write_text(json.dumps(dict(card, source_revision=revision)))
            admissions.check_admissions(self.docs, self.rows)
        for wrong in (None, "abc"):
            with self.assertRaises(ValueError):
                assess_repository(card, dict(repo, snapshot_commit=wrong))
        card["source"] = repo["url"] + "/blob/" + "e" * 40 + "/README.md"
        self.assertFalse(assess_repository(card, repo)["evidence_bound"])
        for ref in ("e" * 40, "main", "eeeeeee"):
            for route in ("blob", "tree", "commit"):
                with self.subTest(ref=ref, route=route):
                    stale = dict(card, source=f"{repo['url']}/{route}/{ref}",
                                 source_revision="e" * 40)
                    card_path.write_text(json.dumps(stale))
                    with self.assertRaises(ValueError):
                        admissions.check_admissions(self.docs, self.rows)
                    with self.assertRaises(ValueError):
                        admissions.cards_for_edition(self.docs, "2026-11-30", self.rows)
        # A separately versioned appraisal can still cite a different repository.
        separate = dict(card, source="https://github.com/example/appraisal/commit/" + "e" * 40,
                        source_revision="e" * 40)
        card_path.write_text(json.dumps(separate))
        admissions.check_admissions(self.docs, self.rows)
        admissions.cards_for_edition(self.docs, "2026-11-30", self.rows)

    def test_carry_preserves_original_and_override_requires_binding(self):
        from collaboration_rubric import METHOD
        history = self.folder.parent
        def dated(day, card):
            (history / (day + ".json")).write_text(json.dumps(
                {"method": METHOD, "edition_date": day, "cards": [card]}))
        dated("2026-11-23", self.card)
        carry = {k: self.card[k] for k in ("id", "effective_from", "appraisal_sha256")}
        carry["carry_from_edition"] = "2026-11-23"
        path = self.folder / "C-101.json"
        path.write_text(json.dumps(carry))
        admissions.check_admissions(self.docs, self.rows)
        path.write_text(json.dumps(dict(carry, ratings=self.card["ratings"])))
        with self.assertRaisesRegex(ValueError, "only provenance"):
            admissions.check_admissions(self.docs, self.rows)
        self.put()
        for field in ("anchor_revision", "appraisal_sha256"):
            bad = dict(self.card)
            bad.pop(field)
            dated("2026-11-30", bad)
            with self.assertRaisesRegex(ValueError, "dated override"):
                admissions.cards_for_edition(self.docs, "2026-11-30", self.rows)
