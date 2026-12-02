"""Tests for the dated corrections allowed on preserved research rows."""
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import validate_corpus_expansion as corpus  # noqa: E402

OLD = {"001": ["001", 'A. Author, ["Title"](https://example.org/a), *Venue*, 2020', "x"]}
GOOD = {"id": "001", "from": "A. Author", "to": "B. Author", "reason": "r",
        "evidence_url": "https://example.org/record", "corrected_date": "2026-12-01"}


class HistoricalCorrectionTests(unittest.TestCase):
    def test_a_listed_correction_changes_only_its_span(self):
        rows, errors = corpus.apply_corrections(OLD, [GOOD])
        self.assertEqual([], errors)
        self.assertEqual('B. Author, ["Title"](https://example.org/a), *Venue*, 2020', rows["001"][1])
        self.assertEqual("A. Author", OLD["001"][1][:9])

    def test_unlisted_rows_and_other_cells_stay_as_they_were(self):
        rows, _ = corpus.apply_corrections(OLD, [])
        self.assertEqual(OLD, rows)
        rows, _ = corpus.apply_corrections(OLD, [GOOD])
        self.assertEqual(["001", rows["001"][1], "x"], rows["001"])

    def test_bad_corrections_are_rejected(self):
        cases = [
            dict(GOOD, id="C-999"),
            dict(GOOD, to="A. Author"),
            dict(GOOD, **{"from": "missing text"}),
            dict(GOOD, reason=""),
            dict(GOOD, evidence_url="http://example.org/record"),
            dict(GOOD, corrected_date="December 1"),
        ]
        for case in cases:
            with self.subTest(case=case):
                _, errors = corpus.apply_corrections(OLD, [case])
                self.assertTrue(errors)

    def test_a_repeated_correction_is_rejected(self):
        _, errors = corpus.apply_corrections(OLD, [GOOD, GOOD])
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
