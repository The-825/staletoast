import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import quote_check as qc
from test_source_rubric import card, scorer, settle

FILLER = "word " * qc.MIN_PAPER_WORDS
PAPER = FILLER + "Our “method” im-\nproves results in\n every setting we tried. We ran it twice on new data. " + FILLER
QUOTE = 'Our "method" improves results in every setting we tried.'


def scored(quote=QUOTE):
    warned = scorer("openai", (3, 1, 2, 2))
    warned["claims_too_much"] = dict(answer=True, quote=quote, unsupported_by="Table 3")
    return card(scorer("anthropic"), warned, fair=settle(3, quote="We ran it twice on new data."))


class QuoteCheckTests(unittest.TestCase):
    def answers(self, value, copies):
        return [row[2] for row in qc.check(value, copies)]

    def test_layout_differences_do_not_hide_a_real_quote(self):
        self.assertEqual(self.answers(scored(), [(PAPER, "html")]), [qc.FOUND, qc.FOUND])

    def test_a_changed_word_is_not_found(self):
        self.assertEqual(self.answers(scored("Our method improves results in most settings we tried."), [(PAPER, "html")]),
                         [qc.NOT_FOUND, qc.FOUND])

    def test_a_wrong_number_is_not_found(self):
        paper = "The effect was g = \u22120.23 with 95% of trials below 1.9% error."
        self.assertEqual(qc.look_up("The effect was g = -0.23 with 95% of trials", [paper]), qc.FOUND)
        for wrong in ("The effect was g = 0.23 with 95% of trials", "The effect was g = -23 with 95% of trials",
                      "of trials below 19% error"):
            self.assertEqual(qc.look_up(wrong, [paper]), qc.NOT_FOUND, wrong)

    def test_a_flipped_comparison_or_exponent_is_not_found(self):
        paper = "The effect was significant at p < 0.05 with a rate of 1e-3 per trial and n \u2265 40."
        self.assertEqual(qc.look_up("significant at p<0.05 with a rate of 1e-3 per trial and n \u2265 40", [paper]), qc.FOUND)
        for wrong in ("The effect was significant at p > 0.05 with a rate", "The effect was significant at p = 0.05 with a rate",
                      "with a rate of 1e+3 per trial", "with a rate of 1e3 per trial", "per trial and n \u2264 40."):
            self.assertEqual(qc.look_up(wrong, [paper]), qc.NOT_FOUND, wrong)

    def test_a_quote_that_stops_inside_a_word_is_not_found(self):
        paper = "The treatment was effectively useless. Later the retreatment was effective, but only once."
        self.assertEqual(qc.look_up("The treatment was effective.", [paper]), qc.NOT_FOUND)
        self.assertEqual(qc.look_up("treatment was effective, but only", [paper]), qc.NOT_FOUND)
        self.assertEqual(qc.look_up("the retreatment was effective, but only once", [paper]), qc.FOUND)
        self.assertEqual(qc.look_up("well known result holds", ["a well-\nknown result holds here"]), qc.FOUND)

    def test_an_unopened_paper_is_never_a_pass_or_a_miss(self):
        rows = qc.check(scored(), [(None, "html: HTTP Error 404"), (None, "pdf: no pdftotext")])
        self.assertEqual([row[2] for row in rows], [qc.UNOPENED, qc.UNOPENED])
        self.assertIn("404", rows[0][3])

    def test_second_copy_is_tried_when_the_first_lacks_the_quote(self):
        self.assertEqual(self.answers(scored(), [(FILLER, "html"), (PAPER, "pdf")]), [qc.FOUND, qc.FOUND])

    def test_ellipsis_parts_must_be_in_order(self):
        self.assertEqual(qc.look_up("improves results in every setting ... ran it twice on new", [PAPER]), qc.FOUND)
        self.assertEqual(qc.look_up("ran it twice on new [...] improves results in every setting", [PAPER]), qc.NOT_FOUND)

    def test_a_scrap_that_could_match_anywhere_is_refused(self):
        for scrap in ("it", "word word", "...", "improves results in every setting ... we"):
            with self.assertRaises(ValueError):
                qc.look_up(scrap, [PAPER])

    def test_third_rating_quotes_are_checked_and_lower_stands_has_none(self):
        value = card(scorer("anthropic"), scorer("openai", (3, 1, 2, 2)), fair=settle(2, "lower stands", ""))
        self.assertEqual(qc.quotes(value), [])
        value["third"] = scorer("google", flagged=True)
        self.assertEqual([where for where, _ in qc.quotes(value)], ["third rating claims too much"])

    def test_html_hides_scripts_and_math_source(self):
        page = "<head><title>x</title></head><p>a <b>b</b><annotation>\\alpha</annotation><script>evil</script> c</p>"
        self.assertEqual(qc.html_text(page).split(), ["a", "b", "c"])

    def test_arxiv_reads_only_the_exact_version(self):
        asked = []

        def get(url):
            asked.append(url)
            if "/html/" in url:
                raise OSError("HTTP Error 404")
            return b"pdf"
        copies = list(qc.read_arxiv("https://arxiv.org/abs/2405.06087v2", get, lambda body: PAPER))
        self.assertEqual(asked, ["https://arxiv.org/html/2405.06087v2", "https://arxiv.org/pdf/2405.06087v2"])
        self.assertEqual([text is None for text, _ in copies], [True, False])
        for source in ("https://arxiv.org/abs/2405.06087", "https://example.org/paper", "https://arxiv.org.evil.example/abs/2405.06087v2"):
            self.assertIsNone(list(qc.read_arxiv(source, self.fail))[0][0])

    def test_a_stub_page_does_not_count_as_the_paper(self):
        copies = list(qc.read_arxiv("https://arxiv.org/abs/2405.06087v2", lambda url: b"<p>No HTML</p>", lambda body: "short"))
        self.assertEqual([text for text, _ in copies], [None, None])

    def test_exit_code(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(qc, "SCORES", Path(folder)):
            Path(folder, "C-001.json").write_text(json.dumps(scored()), encoding="utf-8")
            copy = Path(folder, "copy.txt")
            for text, code in ((PAPER, 0), (FILLER, 1)):
                copy.write_text(text, encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(qc.main(["C-001", "--text", str(copy)]), code)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(qc.main(["C-001"]), 1)
            self.assertIn("2 couldn't open", out.getvalue())


if __name__ == "__main__":
    unittest.main()
