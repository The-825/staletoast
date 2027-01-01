import json
import unittest
import unittest.mock
from copy import deepcopy
from pathlib import Path

import build_catalogs
import build_discovery as discovery
import collaboration_rubric as rubric
import judged_chart as judged
from intake_state import IntakeState

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
COMMIT = "a" * 40


def source(identity="R-900", **mechanisms):
    return dict(id=identity, repository=f"owner/{identity.lower()}", url=f"https://github.com/owner/{identity.lower()}",
                snapshot_commit=COMMIT, snapshot_date="2026-12-01", stars_observed=1, category="agent-runtime",
                license_status="unknown", mechanisms=mechanisms)


def full_mechanisms(code):
    return {name: code for names in judged.DIMENSION_MECHANISMS.values() for name in names}


def hand_card(identity, source_row, rating=3):
    return dict(id=identity, source=source_row["url"], source_revision=source_row["snapshot_commit"],
                evidence_family=f"github:{source_row['repository']}", patterns=[],
                ratings={name: dict(rating=rating, basis="Read the code at the pinned commit.") for name in rubric.WEIGHTS})


class DerivedCardTests(unittest.TestCase):
    def test_unknown_mechanisms_stay_unrated(self):
        card = judged.derive_card(source(**full_mechanisms("U")))
        self.assertTrue(all(value is None for value in card["ratings"].values()))

    def test_readme_read_is_capped_and_direction_never_derived(self):
        card = judged.derive_card(source(**full_mechanisms("V")))
        self.assertEqual({name for name, value in card["ratings"].items() if value is None}, {"direction", "contribution"})
        self.assertEqual({value["rating"] for value in card["ratings"].values() if value}, {judged.DERIVED_CAP})
        self.assertEqual(rubric.assess(card)["established"], sum(w for name, w in rubric.WEIGHTS.items() if name not in {"direction", "contribution"}) / 4)

    def test_checked_absence_scores_zero_not_unknown(self):
        card = judged.derive_card(source(**full_mechanisms("N")))
        self.assertEqual(card["ratings"]["authority"]["rating"], 0)
        self.assertIn("not observed", card["ratings"]["authority"]["basis"])

    def test_one_known_mechanism_rates_its_dimension(self):
        card = judged.derive_card(source(human_authority="P", change_expiry="U"))
        self.assertEqual(card["ratings"]["authority"]["rating"], 1)
        self.assertIsNone(card["ratings"]["coordination"])

    def test_derived_card_is_evidence_bound(self):
        self.assertTrue(rubric.assess(judged.derive_card(source(**full_mechanisms("V"))))["evidence_bound"])


class RepositoryRankingTests(unittest.TestCase):
    def rows(self, *ids):
        return [dict(id=identity) for identity in ids]

    def test_hand_scorecard_overrides_derived_card(self):
        weak, strong = source("R-901", **full_mechanisms("V")), source("R-902", **full_mechanisms("N"))
        ranked, _ = judged.rank_repositories(self.rows("R-901", "R-902"), {"R-901": weak, "R-902": strong},
                                             {"R-902": hand_card("R-902", strong)})
        self.assertEqual([item["id"] for item in ranked], ["R-902", "R-901"])
        self.assertEqual(ranked[0]["basis"], "hand-scorecard")
        self.assertEqual(ranked[1]["basis"], "derived-from-readme")

    def test_partial_hand_scorecard_never_lowers_a_rank(self):
        row = source("R-908", **full_mechanisms("V"))
        card = hand_card("R-908", row)
        card["ratings"] = {name: None for name in rubric.WEIGHTS}
        card["ratings"]["authority"] = dict(rating=1, basis="Read the code at the pinned commit.")
        derived, _ = judged.rank_repositories(self.rows("R-908"), {"R-908": row}, {})
        ranked, _ = judged.rank_repositories(self.rows("R-908"), {"R-908": row}, {"R-908": card})
        self.assertEqual(ranked[0]["score"]["established"], derived[0]["score"]["established"])
        self.assertEqual(ranked[0]["basis"], "hand-scorecard-with-readme")

    def test_hand_rating_beats_readme_rating_for_its_dimension(self):
        row = source("R-909", **full_mechanisms("V"))
        card = hand_card("R-909", row)
        card["ratings"] = {name: None for name in rubric.WEIGHTS}
        card["ratings"]["authority"] = dict(rating=4, basis="Read the code at the pinned commit.")
        ranked, _ = judged.rank_repositories(self.rows("R-909"), {"R-909": row}, {"R-909": card})
        self.assertEqual(ranked[0]["score"]["ratings"]["authority"]["rating"], 4)
        self.assertEqual(ranked[0]["score"]["ratings"]["coordination"]["rating"], judged.DERIVED_CAP)

    def test_hand_zero_beats_readme_one_for_its_dimension(self):
        row = source("R-911", **full_mechanisms("V"))
        card = hand_card("R-911", row)
        card["ratings"] = {name: None for name in rubric.WEIGHTS}
        card["ratings"]["authority"] = dict(rating=0, basis="Read the code: no human gate exists.")
        ranked, _ = judged.rank_repositories(self.rows("R-911"), {"R-911": row}, {"R-911": card})
        self.assertEqual(ranked[0]["score"]["ratings"]["authority"]["rating"], 0)
        self.assertEqual(ranked[0]["score"]["established"], (sum(rubric.WEIGHTS.values()) - rubric.WEIGHTS["direction"] - rubric.WEIGHTS["contribution"] - rubric.WEIGHTS["authority"]) / 4)

    def test_all_null_hand_scorecard_falls_back_to_the_readme_card(self):
        row = source("R-910", **full_mechanisms("V"))
        card = hand_card("R-910", row)
        card["ratings"] = {name: None for name in rubric.WEIGHTS}
        ranked, unranked = judged.rank_repositories(self.rows("R-910"), {"R-910": row}, {"R-910": card})
        self.assertEqual((len(ranked), unranked), (1, []))
        self.assertEqual(ranked[0]["basis"], "derived-from-readme")

    def test_stale_hand_scorecard_falls_back_to_derived(self):
        row = source("R-903", **full_mechanisms("V"))
        card = hand_card("R-903", row)
        card["source_revision"] = "b" * 40
        ranked, _ = judged.rank_repositories(self.rows("R-903"), {"R-903": row}, {"R-903": card})
        self.assertEqual(ranked[0]["basis"], "derived-from-readme")

    def test_all_unknown_repository_is_not_ranked(self):
        ranked, unranked = judged.rank_repositories(self.rows("R-904"), {"R-904": source("R-904", **full_mechanisms("U"))}, {})
        self.assertEqual((ranked, unranked), ([], ["R-904"]))

    def test_ties_share_a_rank_group_and_breadth_breaks_them(self):
        broad = source("R-905", **full_mechanisms("V"))
        thin = source("R-906", **full_mechanisms("V"))
        thin["mechanisms"]["human_authority"] = "N"
        thin["mechanisms"]["change_expiry"] = "V"
        twin = source("R-907", **full_mechanisms("V"))
        sources = {row["id"]: row for row in (broad, thin, twin)}
        ranked, _ = judged.rank_repositories(self.rows("R-906", "R-907", "R-905"), sources, {})
        self.assertEqual([item["id"] for item in ranked], ["R-905", "R-907", "R-906"])
        self.assertEqual([item["rank_group"] for item in ranked], [1, 1, 3])


class EditionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.priorities = json.loads((DOCS / "staletoast-appraisal-priorities.json").read_text(encoding="utf-8"))
        cls.landscape = json.loads((DOCS / "collaborative-intelligence-repository-landscape.json").read_text(encoding="utf-8"))
        cls.state = IntakeState(DOCS)
        cls.catalog = build_catalogs.research_catalog(DOCS)
        cls.prior = [row for row in discovery.editions() if row["edition_date"] < judged.FIRST_EDITION]
        cls.edition = judged.build(DOCS, judged.FIRST_EDITION, cls.priorities, cls.landscape, cls.prior, cls.state)

    def test_method_and_publishable(self):
        self.assertEqual(self.edition["method_version"], judged.METHOD)
        discovery.verify_publishable(self.edition)

    def test_charts_are_full_and_ordered_by_points(self):
        for chart in self.edition["charts"].values():
            entries = chart["entries"]
            self.assertEqual(len(entries), 100)
            points = [entry["judgment"]["points"] for entry in entries]
            self.assertEqual(points, sorted(points, reverse=True))
            self.assertEqual([entry["position"] for entry in entries], list(range(1, 101)))

    def test_equal_points_share_a_group_and_group_is_never_ahead_of_position(self):
        for chart in self.edition["charts"].values():
            for entry in chart["entries"]:
                self.assertLessEqual(entry["priority_group"], entry["position"])

    def test_every_entry_shows_the_evidence_for_each_rating(self):
        for chart in self.edition["charts"].values():
            for entry in chart["entries"]:
                for rating in entry["judgment"]["ratings"].values():
                    if rating is not None:
                        self.assertTrue(rating["basis"].strip())

    def test_no_movement_is_claimed_across_a_method_change(self):
        for chart in self.edition["charts"].values():
            for entry in chart["entries"]:
                self.assertIsNone(entry["movement"])
                self.assertIsNone(entry["previous_position"])

    def test_carried_over_entries_are_continuing_without_movement(self):
        last = self.prior[-1]["charts"]["research"]["entries"]
        carried = {entry["id"] for entry in last}
        entries = self.edition["charts"]["research"]["entries"]
        shared = [entry for entry in entries if entry["id"] in carried]
        self.assertTrue(shared)
        self.assertTrue(all(entry["entry_state"] == "continuing" for entry in shared))
        self.assertTrue(all(entry["peak_position"] == entry["position"] for entry in entries))

    def test_cutoff_tie_count_is_the_off_chart_records_in_the_cutoff_group(self):
        rows = [row for row in self.priorities["research"]
                if not row.get("automated_screen") and row.get("appraisal_state") != "automated-screen"]
        ranked, _ = judged.rank_research(rows, self.catalog)
        group = ranked[99]["graded"]["rank_group"]
        expected = sum(item["graded"]["rank_group"] == group for item in ranked[100:])
        self.assertGreater(expected, 0)
        self.assertEqual(self.edition["charts"]["research"]["cutoff_tied_outside_chart"], expected)

    def test_movement_follows_rank_group_not_position_inside_a_tie(self):
        entries = self.edition["charts"]["research"]["entries"]
        tied = next(entry for entry in entries if entry["priority_group"] < entry["position"])
        prior = deepcopy(self.edition)
        row = next(entry for entry in prior["charts"]["research"]["entries"] if entry["id"] == tied["id"])
        row["position"], row["priority_group"] = 90, 90
        later = judged.make_edition("2026-12-11", self.priorities, self.landscape, self.prior + [prior],
                                    self.catalog, {}, self.state.held_ids("repository"))
        now = next(entry for entry in later["charts"]["research"]["entries"] if entry["id"] == tied["id"])
        self.assertEqual(now["movement"], 90 - tied["priority_group"])
        self.assertNotEqual(now["movement"], 90 - tied["position"])

    def cutoff_ties(self, tail):
        def fake(rows, catalog):
            groups = list(range(1, 100)) + tail
            made = [dict(row, graded=dict(points=50, ratings={"design": dict(rating=2, basis="b")}, rank_group=group))
                    for row, group in zip(rows, groups)]
            return made, []
        with unittest.mock.patch.object(judged, "rank_research", fake):
            edition = judged.make_edition("2026-12-11", self.priorities, self.landscape, self.prior + [self.edition],
                                          self.catalog, {}, self.state.held_ids("repository"))
        return edition["charts"]["research"]

    def test_cutoff_tie_count_uses_the_group_of_the_hundredth_entry(self):
        chart = self.cutoff_ties([100, 100, 102])
        self.assertEqual((len(chart["entries"]), chart["cutoff_tied_outside_chart"], len(chart["off_chart_ids"])), (100, 1, 2))

    def test_no_cutoff_tie_is_reported_when_the_next_record_is_in_a_lower_group(self):
        chart = self.cutoff_ties([100, 101, 101])
        self.assertEqual((len(chart["entries"]), chart["cutoff_tied_outside_chart"], len(chart["off_chart_ids"])), (100, 0, 2))

    def test_equal_points_with_different_design_get_different_rank_groups(self):
        def study(identity, design, depth):
            return dict(id=identity, title="Synthetic study", family=f"FAM-{identity}", claims=["CI-001"],
                        design=design, levelEvidence="", directness="D3 target-like", horizon="longitudinal",
                        review_depth=depth, appraisal_state="source-screened")
        catalog = [study("A", "Randomized field experiment", "screened-structural"),
                   study("B", "Controlled experiment", "selected-full-text")]
        ranked, unranked = judged.rank_research([dict(id="A"), dict(id="B")], catalog)
        self.assertEqual(unranked, [])
        self.assertEqual(ranked[0]["graded"]["points"], ranked[1]["graded"]["points"])
        self.assertEqual([item["id"] for item in ranked], ["A", "B"])
        self.assertEqual([item["graded"]["rank_group"] for item in ranked], [1, 2])

    def test_movement_is_measured_in_rank_groups_and_peak_uses_same_method_editions(self):
        prior = deepcopy(self.edition)
        entries = prior["charts"]["research"]["entries"]
        moved = entries[49]
        moved["position"], moved["priority_group"] = 1, 1
        entries[0]["position"], entries[0]["priority_group"] = 50, 50
        later = judged.make_edition("2026-12-11", self.priorities, self.landscape, self.prior + [prior],
                                    self.catalog, {}, self.state.held_ids("repository"))
        now = next(entry for entry in later["charts"]["research"]["entries"] if entry["id"] == moved["id"])
        self.assertEqual(now["previous_position"], 1)
        self.assertEqual(now["peak_position"], 1)
        self.assertEqual(now["movement"], 1 - now["priority_group"])
        self.assertLess(now["movement"], 0)
        self.assertGreaterEqual(now["appearances"], 2)

    def test_second_judged_edition_reports_movement(self):
        later = judged.make_edition("2026-12-11", self.priorities, self.landscape, self.prior + [self.edition],
                                    self.catalog, {}, self.state.held_ids("repository"))
        first = later["charts"]["research"]["entries"][0]
        self.assertEqual(first["movement"], 0)
        self.assertEqual(first["previous_position"], first["position"])

    def later(self, edition_date, prior):
        return judged.build(DOCS, edition_date, self.priorities, self.landscape, prior, self.state)

    def test_later_editions_judge_papers_and_carry_the_repository_chart(self):
        later = self.later("2026-12-31", self.prior + [self.edition])
        old, new = self.edition["charts"]["repositories"], later["charts"]["repositories"]
        self.assertEqual(new["carried_from"], "2026-12-04")
        self.assertNotIn("carried_from", later["charts"]["research"])
        self.assertEqual([(row["id"], row["position"], row["judgment"], row["appearances"]) for row in old["entries"]],
                         [(row["id"], row["position"], row["judgment"], row["appearances"]) for row in new["entries"]])
        self.assertEqual({(row["movement"], row["entry_state"]) for row in new["entries"]}, {(0, "continuing")})
        self.assertNotIn("carried_from", old)
        discovery.verify_publishable(later)

    def test_a_chart_carried_twice_names_the_edition_that_judged_it(self):
        first = self.later("2026-12-31", self.prior + [self.edition])
        second = self.later("2027-01-07", self.prior + [self.edition, first])
        self.assertEqual(second["charts"]["repositories"]["carried_from"], "2026-12-04")

    def test_a_carried_chart_is_not_another_appearance(self):
        carried = self.later("2026-12-31", self.prior + [self.edition])
        def resumed(prior):
            edition = judged.make_edition("2027-01-07", self.priorities, self.landscape, prior, self.catalog, {},
                                          self.state.held_ids("repository"))
            return {row["id"]: row["appearances"] for row in edition["charts"]["repositories"]["entries"]}
        self.assertEqual(resumed(self.prior + [self.edition]), resumed(self.prior + [self.edition, carried]))

    def test_only_a_chart_from_this_method_can_be_carried(self):
        with self.assertRaises(ValueError):
            self.later("2026-12-31", self.prior)

    def test_scorecard_outside_eligibility_is_refused(self):
        stray = source("R-NOPE", **full_mechanisms("V"))
        with self.assertRaises(ValueError):
            judged.make_edition("2026-12-04", self.priorities, self.landscape, self.prior, self.catalog,
                                {"R-NOPE": hand_card("R-NOPE", stray)}, self.state.held_ids("repository"))

    def test_edition_must_follow_latest_frozen_date(self):
        with self.assertRaises(ValueError):
            judged.make_edition(self.prior[-1]["edition_date"], self.priorities, self.landscape, self.prior,
                                self.catalog, {}, self.state.held_ids("repository"))

    def test_unfilled_chart_is_not_publishable(self):
        broken = deepcopy(self.edition)
        broken["charts"]["research"]["entries"].pop()
        with self.assertRaises(ValueError):
            discovery.verify_publishable(broken)

    def test_history_accepts_the_judged_method(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / "2026-12-04.json").write_text(json.dumps(self.edition), encoding="utf-8")
            self.assertEqual(discovery.editions(path)[0]["method_version"], judged.METHOD)


if __name__ == "__main__":
    unittest.main()
