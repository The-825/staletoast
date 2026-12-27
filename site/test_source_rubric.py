import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest import mock

import source_rubric as sr


def scorer(family, ratings=(2, 1, 2, 2), flagged=False, read="full text and appendices"):
    return dict(agent=family, family=family, date="2026-12-26", answer=f"https://example.org/{family}", read=read,
                saw_other_rating=False,
                claim="It helps.", result="Table 2.",
                ratings={name: dict(rating=value, evidence="Section 4") for name, value in zip(sr.QUESTIONS, ratings)},
                claims_too_much=dict(answer=flagged, quote="Always better | wow" if flagged else "",
                                     unsupported_by="Table 3" if flagged else ""))


def card(*scorers, **settled):
    return dict(id="C-001", rubric=sr.RUBRIC, source="https://example.org/paper", version="v1",
                scorers=list(scorers), settled=settled)


def settle(rating, by="proof", quote="We ran it twice."):
    return dict(rating=rating, by=by, quote=quote, agreed="https://example.org/yes" if by == "proof" else "", note="Settles it.")


class SourceRubricTests(unittest.TestCase):
    def refuses(self, value, message):
        with self.assertRaisesRegex(ValueError, message):
            sr.assess(value)

    def test_one_scorer_has_no_total(self):
        result = sr.assess(card(scorer("anthropic")))
        self.assertEqual((result["status"], result["total"], result["matched"]), ("one scorer", None, None))

    def test_two_matching_families_give_a_total(self):
        result = sr.assess(card(scorer("anthropic"), scorer("openai")))
        self.assertEqual((result["status"], result["total"], result["matched"]), ("final", 43.75, 4))

    def test_same_family_is_not_a_second_scorer(self):
        self.refuses(card(scorer("openai"), scorer("openai")), "two different model families")

    def test_open_gap_shows_both_ratings_and_no_total(self):
        result = sr.assess(card(scorer("anthropic"), scorer("openai", (3, 1, 2, 2))))
        self.assertEqual((result["status"], result["total"], result["matched"]), ("gaps not settled", None, 3))
        self.assertEqual(result["ratings"]["fair"], "2 or 3")

    def test_settled_gap_gives_a_total_and_keeps_the_first_match_count(self):
        pair = scorer("anthropic"), scorer("openai", (3, 1, 2, 2))
        for item in (settle(3), settle(2, "lower stands", "")):
            result = sr.assess(card(*pair, fair=item))
            self.assertEqual((result["status"], result["matched"]), ("final", 3))
            self.assertEqual(result["ratings"]["fair"], item["rating"])

    def test_settling_rules(self):
        pair = scorer("anthropic", (1, 1, 2, 2)), scorer("openai", (3, 1, 2, 2))
        self.refuses(card(*pair, fair=settle(3, "lower stands")), "keeps the lower one")
        self.refuses(card(*pair, fair=settle(4)), "between the two ratings")
        self.refuses(card(*pair, fair=settle(2, quote="")), "quoted proof")
        self.refuses(card(*pair, fair=settle(2), setting=settle(1)), "already matched")
        self.refuses(card(pair[0], fair=settle(2)), "nothing to settle")

    def test_unknown_is_never_a_total_or_a_match(self):
        both = scorer("anthropic", (2, 1, 2, "unknown")), scorer("openai", (2, 1, 2, "unknown"))
        result = sr.assess(card(*both))
        self.assertEqual((result["status"], result["total"], result["matched"]), ("not fully checked", None, 3))
        half = scorer("anthropic", (2, 1, 2, "unknown")), scorer("openai")
        self.assertEqual(sr.assess(card(*half))["status"], "gaps not settled")
        self.refuses(card(*half, checkable=settle(2, "lower stands")), "two known ratings")
        self.refuses(card(*half, checkable=settle("unknown")), "needs a rating")
        self.refuses(card(*half, checkable=settle(3)), "only known one")
        self.assertEqual(sr.assess(card(*half, checkable=settle(2)))["status"], "final")
        self.refuses(card(*both, checkable=settle(4)), "unknown to both")

    def test_settling_by_proof_needs_the_other_scorer(self):
        alone = dict(settle(3), agreed="")
        self.refuses(card(scorer("anthropic"), scorer("openai", (3, 1, 2, 2)), fair=alone), "other scorer agreeing")

    def test_a_score_that_was_not_blind_has_no_total(self):
        seen = dict(scorer("openai"), saw_other_rating=True)
        result = sr.assess(card(scorer("anthropic"), seen))
        self.assertEqual((result["status"], result["total"]), ("not scored blind", None))

    def test_two_scorers_need_their_own_answers_and_true_families(self):
        copied = dict(scorer("openai"), answer="https://example.org/anthropic")
        self.refuses(card(scorer("anthropic"), copied), "separate answer link")
        self.refuses(card(scorer("anthropic"), dict(scorer("openai"), agent="Claude Code")), "not from openai")

    def test_arxiv_link_and_version_must_match(self):
        good = dict(card(scorer("anthropic")), source="https://arxiv.org/abs/2612.00001v1")
        self.assertEqual(sr.assess(good)["status"], "one scorer")
        self.refuses(dict(good, version="v9"), "the version it names")
        self.refuses(dict(good, source="https://arxiv.org/abs/2612.00001"), "the version it names")
        self.refuses(dict(good, version="1"), "look like v1")

    def test_partial_reading_is_shown(self):
        result = sr.assess(card(scorer("anthropic"), scorer("openai", read="partial text")))
        self.assertEqual((result["status"], result["read"]), ("final", "partial text"))

    def test_abstract_alone_gives_no_total(self):
        result = sr.assess(card(scorer("anthropic"), scorer("openai", read="abstract only")))
        self.assertEqual((result["status"], result["total"], result["read"]), ("abstract only", None, "abstract only"))

    def test_warning_never_changes_the_total(self):
        plain = sr.assess(card(scorer("anthropic"), scorer("openai")))
        warned = sr.assess(card(scorer("anthropic", flagged=True), scorer("openai")))
        self.assertEqual((plain["total"], plain["flagged"]), (warned["total"], 0))
        self.assertEqual(warned["quotes"], ["Always better | wow"])

    def test_third_rating_is_shown_and_changes_nothing_else(self):
        gap = scorer("anthropic"), scorer("openai", (3, 1, 2, 2))
        cards = (card(scorer("anthropic"), scorer("openai")), card(*gap), card(*gap, fair=settle(3)),
                 card(scorer("anthropic"), scorer("openai", (2, 1, 2, "unknown"))),
                 card(scorer("anthropic"), dict(scorer("openai"), saw_other_rating=True)),
                 card(scorer("anthropic"), scorer("openai", read="abstract only")))
        third = dict(scorer("google", (4, 4, 4, "unknown"), flagged=True, read="abstract only"), agent="Gemini", saw_other_rating=True)
        for item in cards:
            plain, with_third = sr.assess(item), sr.assess(dict(item, third=third))
            self.assertEqual(with_third.pop("third"), third)
            self.assertIsNone(plain.pop("third"))
            self.assertEqual(plain, with_third)
        row = sr.render([dict(sr.assess(dict(cards[0], third=third)), title="A", source="https://example.org/paper", version="v1")])
        self.assertIn("| No | Gemini: Fair comparison 4, Real setting 4, Holds up 4, Checkable unknown; "
                      'says it claims too much: "Always better \\| wow"; read abstract only; not blind |', row)

    def test_third_rating_rules(self):
        pair, third = (scorer("anthropic"), scorer("openai")), scorer("google")
        self.refuses(dict(card(pair[0]), third=third), "both scorers before")
        self.refuses(dict(card(*pair), third=dict(third, family="openai")), "hasn't scored it")
        self.refuses(dict(card(*pair), third=dict(third, answer="https://example.org/openai")), "its own answer link")
        self.refuses(dict(card(*pair), third=scorer("google", (5, 1, 2, 2))), "third rating fair must be 0 to 4")
        self.refuses(dict(card(*pair), third=None), "third rating must have exactly")
        self.refuses(dict(card(*pair), fourth=third), "must have exactly")
        self.refuses([], "must be an object")

    def test_gemini_can_be_one_of_the_two(self):
        self.assertEqual(sr.assess(card(scorer("anthropic"), scorer("google")))["status"], "final")

    def test_bad_values_are_refused(self):
        good = card(scorer("anthropic"))
        for path, value, message in (
                (("ratings", "fair", "rating"), True, "0 to 4"),
                (("ratings", "fair", "rating"), 5, "0 to 4"),
                (("ratings", "fair", "evidence"), " ", "filled in"),
                (("claims_too_much", "answer"), True, "quoted sentence"),
                (("claims_too_much", "quote"), "Hm", "answers no"),
                (("family",), "claude", "family must be"),
                (("answer",), "x", "https link"),
                (("saw_other_rating",), "no", "true or false"),
                (("date",), 20261226, "YYYY-MM-DD"),
                (("date",), "2026-13-40", "scorer 1 date is not a real day"),
                (("read",), "skimmed", "read must be")):
            bad = deepcopy(good)
            target = bad["scorers"][0]
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            with self.subTest(path=path, value=value):
                self.refuses(bad, message)
        self.refuses(dict(good, source="javascript:alert(1)"), "https link")
        self.refuses(dict(good, rubric="research-evidence-v1"), "was not scored on")

    def test_load_checks_the_catalog_and_skips_held_papers(self):
        with tempfile.TemporaryDirectory() as folder:
            docs = Path(folder)
            (docs / sr.FOLDER).mkdir()
            path = docs / sr.FOLDER / "C-001.json"
            path.write_text(json.dumps(card(scorer("anthropic", flagged=True), scorer("openai"))), encoding="utf-8")
            with mock.patch.object(sr, "IntakeState") as state:
                state.return_value.held_ids.return_value = set()
                page = sr.render(sr.load(docs, [dict(id="C-001", title="A | B", url="https://example.org/paper")]))
                self.assertIn("| 43.75 | 4 of 4 | 2 | 1 | 2 | 2 | full text and appendices | "
                              'Yes, said 1 of 2: "Always better \\| wow" | None |', page)
                self.assertIn("A \\| B", page)
                with self.assertRaisesRegex(ValueError, "a different paper"):
                    sr.load(docs, [dict(id="C-001", title="B", url="https://example.org/other")])
                with self.assertRaisesRegex(ValueError, "not a paper in the research catalog"):
                    sr.load(docs, [])
                state.return_value.held_ids.return_value = {"C-001"}
                self.assertEqual(sr.load(docs, []), [])
                path.rename(path.with_name("C-002.json"))
                with self.assertRaisesRegex(ValueError, "named after its record ID"):
                    sr.load(docs, [])

    def test_the_guide_example_is_a_valid_file(self):
        guide = (sr.DOCS / "staletoast-paper-scoring.md").read_text(encoding="utf-8")
        self.assertEqual(sr.assess(json.loads(guide.split("```json")[1].split("```")[0]))["status"], "one scorer")

    def test_committed_scores_and_list_are_current(self):
        self.assertEqual((sr.DOCS / sr.LIST).read_text(encoding="utf-8"), sr.render(sr.load()))


if __name__ == "__main__":
    unittest.main()
