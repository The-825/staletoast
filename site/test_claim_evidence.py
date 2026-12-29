import unittest
from copy import deepcopy

import build_catalogs
import claim_evidence as ce


def claim():
    return {"id": "CI-900", "supports": "001, 002", "against": [{"label": "Contrary or limiting evidence", "text": "003"}]}


def entry():
    item = {"read": "record", "reason": "Compares people working with the tool against people working without it."}
    return {"reviewed": "2026-12-28", "supports": {"001": dict(item), "002": dict(item)}, "limits": {"003": dict(item)},
            "left_out": {"004": "It never compares the tool with anything, so it can't test the claim."}}


class ClaimEvidenceTests(unittest.TestCase):
    def refuses(self, change, message, base=None):
        reasons, target = entry(), base or claim()
        change(reasons)
        with self.assertRaisesRegex(ValueError, message):
            ce.attach([target], {"CI-900": reasons})

    def test_complete_reasons_attach_in_register_order(self):
        done = ce.attach([claim()], {"CI-900": entry()})[0]["reasons"]
        self.assertEqual([row["id"] for row in done["supports"]], ["001", "002"])
        self.assertEqual([row["id"] for row in done["limits"]], ["003"])

    def test_missing_or_thin_reason_fails(self):
        self.refuses(lambda e: e["supports"].pop("002"), "no reason for: 002")
        self.refuses(lambda e: e["limits"].pop("003"), "no reason for: 003")
        self.refuses(lambda e: e["supports"]["001"].update(reason=" "), "needs a reason")
        self.refuses(lambda e: e["supports"]["001"].update(reason="Relevant."), "needs a reason")
        self.refuses(lambda e: e["left_out"].update({"004": ""}), "needs a reason")

    def test_reasons_must_match_the_register(self):
        self.refuses(lambda e: e["supports"].update({"009": e["supports"]["001"]}), "doesn't list: 009")
        self.refuses(lambda e: e["left_out"].update({"001": e["left_out"]["004"]}), "after leaving it out: 001")
        self.refuses(lambda e: e["supports"]["001"].update(read="skimmed"), "read must be one of")
        both = {**claim(), "against": [{"label": "Contrary evidence", "text": "001"}]}
        self.refuses(lambda e: e.update(limits={"001": e["supports"]["001"]}), "twice", both)
        with self.assertRaisesRegex(ValueError, "register doesn't have: CI-901"):
            ce.attach([claim()], {"CI-901": entry()})

    def test_paper_must_be_in_the_catalog(self):
        done = ce.attach([claim()], {"CI-900": entry()})
        ce.check_papers(done, {"001", "002", "003", "004"})
        with self.assertRaisesRegex(ValueError, "004, which isn't in the research catalog"):
            ce.check_papers(done, {"001", "002", "003"})

    def test_lists_and_links(self):
        self.assertEqual(ce.paper_ids("001, 033-035, C-442"), ["001", "033", "034", "035", "C-442"])
        self.assertIsNone(ce.paper_ids("066 and 068 show both"))
        self.assertEqual(ce.absolute_links("[a](b.md) [c](https://x.org)"), f"[a]({ce.BLOB}b.md) [c](https://x.org)")

    def test_real_claims_all_show_what_limits_them(self):
        claims = build_catalogs.claim_catalog()
        for item in claims:
            labels = {row["label"] for row in item["against"]}
            self.assertTrue(labels - {"Source check", "Boundary"}, item["id"])
        covered = next(item for item in claims if item["id"] == "CI-001")
        self.assertTrue(covered["reasons"]["limits"])

    def test_a_paper_added_to_the_real_register_needs_a_reason(self):
        claims = [deepcopy(item) for item in build_catalogs.claim_catalog()]
        next(item for item in claims if item["id"] == "CI-001")["supports"] += ", 003"
        with self.assertRaisesRegex(ValueError, "no reason for: 003"):
            ce.attach(claims, ce.load(build_catalogs.DOCS))


if __name__ == "__main__":
    unittest.main()
