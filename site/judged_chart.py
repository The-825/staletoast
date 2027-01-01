"""Judged Hot 100 chart method (collaborative-intelligence-v2).

Both charts are ranked by points a record has earned on a published rubric, with the
evidence behind each rating shown. Research uses research_rubric (research-evidence-v1).
Repositories use the seven-dimension collaboration rubric: a hand scorecard when one is
pinned to the current source, otherwise a card derived from the recorded README mechanism
codes. A README read credits a dimension at most 1 of 4, and direction and contribution
are never derived, so those stay "not yet read" instead of scoring zero.
"""
from __future__ import annotations

import copy
import hashlib
import json
from datetime import date

import build_discovery as discovery
import collaboration_rubric as rubric
import research_rubric

METHOD = discovery.METHOD_JUDGED
FIRST_EDITION = "2026-12-04"
DERIVED_CAP = 1
# D-17: editions after this date judge papers only. The repository chart is carried over until its own scoring test passes.
PAPERS_ONLY_AFTER = "2026-12-04"

DIMENSION_MECHANISMS = {
    "authority": ("human_authority", "change_expiry"),
    "coordination": ("collaboration_topology", "trace_recovery", "memory_context"),
    "execution": ("workflow_state", "interoperability"),
    "outcomes": ("collaboration_baseline", "cost_burden"),
    "evidence": ("evaluation_surface", "independent_verification"),
}
CODE_WORDS = {"V": "visible", "P": "partial", "N": "not observed", "O": "outside scope", "U": "unknown"}
BREADTH_POINTS = {"V": 2, "P": 1}


def derive_card(source):
    """Card built from README mechanism codes only. All-unknown dimensions stay unrated."""
    mechanisms = source.get("mechanisms") or {}
    ratings = {name: None for name in rubric.WEIGHTS}
    for dimension, names in DIMENSION_MECHANISMS.items():
        known = [(name, mechanisms.get(name, "U")) for name in names if mechanisms.get(name, "U") != "U"]
        if not known:
            continue
        seen = any(code in BREADTH_POINTS for _, code in known)
        detail = ", ".join(f"{name.replace('_', ' ')} {CODE_WORDS[code]}" for name, code in known)
        ratings[dimension] = dict(
            rating=DERIVED_CAP if seen else 0,
            basis=f"README only: {detail}. A README read credits at most {DERIVED_CAP} of 4.")
    return dict(id=source["id"], source=source["url"], source_revision=source["snapshot_commit"],
                evidence_family=f"github:{source['repository']}", patterns=[], ratings=ratings)


def breadth(source):
    """Tie-break only: how much of the 11 recorded mechanisms the README shows."""
    mechanisms = source.get("mechanisms") or {}
    return sum(BREADTH_POINTS.get(code, 0) for code in mechanisms.values())


def _group(rows, key):
    previous, group = None, 0
    for position, row in enumerate(rows, 1):
        if key(row) != previous:
            group, previous = position, key(row)
        row["rank_group"] = group


def rank_repositories(rows, sources, hand_cards):
    ranked, unranked = [], []
    for row in rows:
        source = sources[row["id"]]
        derived = derive_card(source)
        hand = hand_cards.get(row["id"])
        score, basis = rubric.assess(derived), "derived-from-readme"
        if hand and rubric.assess(hand, expected_commit=source["snapshot_commit"])["evidence_bound"]:
            # A pinned hand rating beats the README rating for its dimension. Dimensions it leaves unread keep the README rating, so reading code never lowers a rank.
            merged = dict(hand, ratings={name: hand["ratings"].get(name) or derived["ratings"][name] for name in rubric.WEIGHTS})
            score = rubric.assess(merged, expected_commit=source["snapshot_commit"])
            used = [name for name in rubric.WEIGHTS if hand["ratings"].get(name)]
            basis = ("hand-scorecard" if len(used) == len(rubric.WEIGHTS)
                     else "hand-scorecard-with-readme" if used else "derived-from-readme")
        if not score["evidence_bound"] or score["unresolved"] == sum(rubric.WEIGHTS.values()):
            unranked.append(row["id"])
            continue
        ranked.append(dict(row, score=score, basis=basis, breadth=breadth(source)))
    ranked.sort(key=lambda item: (-item["score"]["established"], -item["breadth"], item["id"]))
    _group(ranked, lambda item: (item["score"]["established"], item["breadth"]))
    return ranked, unranked


def rank_research(rows, catalog):
    eligible = {row["id"] for row in rows}
    graded = [item for item in research_rubric.rank(catalog) if item["id"] in eligible]
    graded_ids = {item["id"] for item in graded}
    by_id = {row["id"]: row for row in rows}
    for item in graded:
        item["rank_group"] = None
    _group(graded, lambda item: (-item["points"], *(-item["ratings"][name]["rating"] for name in ("design", "directness", "depth"))))
    return [dict(by_id[item["id"]], graded=item) for item in graded], sorted(eligible - graded_ids)


def _repository_judgment(item):
    score = item["score"]
    return dict(method=rubric.METHOD, basis=item["basis"], points=score["established"],
                not_yet_read_points=score["unresolved"], breadth=item["breadth"],
                ratings={name: (dict(rating=value["rating"], basis=value["basis"]) if value else None)
                         for name, value in score["ratings"].items()})


def _research_judgment(item):
    graded = item["graded"]
    return dict(method=research_rubric.METHOD, basis="catalog-record", points=graded["points"],
                ratings={name: dict(rating=value["rating"], basis=value["basis"])
                         for name, value in graded["ratings"].items()})


def make_edition(edition_date, priorities, landscape, prior_editions, catalog, hand_cards, held_repository_ids=None, carry=()):
    if date.fromisoformat(edition_date).isoformat() != edition_date:
        raise ValueError("chart dates must use YYYY-MM-DD")
    if prior_editions and edition_date <= prior_editions[-1]["edition_date"]:
        raise ValueError("new chart editions must follow the latest frozen date")
    sources = {row["id"]: row for row in landscape["repositories"]}
    if len(sources) != len(landscape["repositories"]):
        raise ValueError("duplicate source repository IDs")
    held = set(held_repository_ids or ())
    if not held <= sources.keys():
        raise ValueError("held repository is absent from the retained ledger")
    sources = {identity: row for identity, row in sources.items() if identity not in held}
    for kind in ("research", "repositories"):
        ids = [row["id"] for row in priorities[kind]]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate priority IDs")
    if {row["id"] for row in priorities["repositories"]} != set(sources):
        raise ValueError("repository priorities do not cover the ledger")
    eligible = dict(
        research=[row for row in priorities["research"]
                  if not row.get("automated_screen") and row.get("appraisal_state") != "automated-screen"],
        repositories=[row for row in priorities["repositories"]
                      if row["review_depth"] == "readme-screened" and row.get("appraisal_state") != "automated-screen"])
    unused = set(hand_cards) - {row["id"] for row in eligible["repositories"]}
    if unused:
        raise ValueError("scorecard ID outside current chart eligibility")
    result = dict(schema_version=1, edition_date=edition_date, method_version=METHOD,
                  question=priorities["named_question"], charts={})
    result["scorecards_sha256"] = hashlib.sha256(json.dumps(hand_cards, sort_keys=True).encode()).hexdigest()
    research_rows, unranked_research = rank_research(eligible["research"], catalog)
    repository_rows, unranked_repositories = rank_repositories(eligible["repositories"], sources, hand_cards)
    ranked = dict(research=research_rows, repositories=repository_rows)
    unranked = dict(research=unranked_research, repositories=unranked_repositories)
    last = prior_editions[-1] if prior_editions else None
    if carry and (last is None or last["method_version"] != METHOD):
        raise ValueError("only a chart judged by this method can be carried over")
    for kind in ("research", "repositories"):
        if kind in carry:
            chart = copy.deepcopy(last["charts"][kind])
            chart.setdefault("carried_from", last["edition_date"])
            for entry in chart["entries"]:
                entry.update(entry_state="continuing", previous_position=entry["position"], movement=0)
            result["charts"][kind] = chart
            continue
        # A carried chart repeats an earlier one, so it is not another appearance.
        judged_editions = [edition for edition in prior_editions if "carried_from" not in edition["charts"][kind]]
        rows = ranked[kind]
        group_of = (lambda row: row["rank_group"]) if kind == "repositories" else (lambda row: row["graded"]["rank_group"])
        comparable = last is not None and last["method_version"] == METHOD
        previous = {row["id"]: row for row in last["charts"][kind]["entries"]} if last else {}
        entries = []
        for position, row in enumerate(rows[:100], 1):
            appearances = [entry for edition in judged_editions
                           for entry in edition["charts"][kind]["entries"] if entry["id"] == row["id"]]
            old = previous.get(row["id"])
            same_method = [entry["position"] for edition in judged_editions if edition["method_version"] == METHOD
                           for entry in edition["charts"][kind]["entries"] if entry["id"] == row["id"]]
            judgment = _research_judgment(row) if kind == "research" else _repository_judgment(row)
            entry = dict(id=row["id"], position=position, title=row.get("title", row.get("repository")),
                         url=discovery.public_url(row["url"]), claims=row["claims"], family=row["family"],
                         priority_group=group_of(row),
                         reason=f"Earned {judgment['points']:g} of 100 points on the published rubric",
                         evidence_depth=row["review_depth"],
                         previous_position=old["position"] if old and comparable else None,
                         movement=old["priority_group"] - group_of(row) if old and comparable else None,
                         entry_state="continuing" if old else ("reentry" if appearances else "new"),
                         peak_position=min([position] + same_method),
                         appearances=len(appearances) + 1, judgment=judgment)
            if kind == "research":
                entry.update(record_state=row["record_state"], directness=row["directness"], horizon=row["horizon"])
            else:
                source = sources[row["id"]]
                entry.update(snapshot_commit=source["snapshot_commit"], reviewed_date=source["snapshot_date"],
                             category=source["category"], license_status=source["license_status"],
                             stars_observed=source["stars_observed"],
                             stars_observed_date=source.get("popularity_observed_date", source.get(
                                 "stars_observed_date", landscape["popularity_observed_date"])))
            entries.append(entry)
        cutoff = group_of(rows[99]) if len(rows) >= 100 else None
        result["charts"][kind] = dict(
            eligible_count=len(rows), archive_count=len(priorities[kind]), entries=entries,
            cutoff_tied_outside_chart=sum(group_of(row) == cutoff for row in rows[100:]) if cutoff else 0,
            off_chart_ids=[row["id"] for row in rows[100:]],
            judged_count=len(rows), not_yet_judged_ids=unranked[kind])
    return result


def build(docs, edition_date, priorities, landscape, earlier, state):
    """Judged edition for a docs folder. Papers are judged each week; see PAPERS_ONLY_AFTER for repositories."""
    import build_catalogs
    held_all = state.held_ids("research") | state.held_ids("repository")
    return make_edition(edition_date, priorities, landscape, earlier, build_catalogs.research_catalog(docs),
                        rubric.load_cards_through(docs, edition_date, held_ids=held_all),
                        state.held_ids("repository"),
                        carry=("repositories",) if edition_date > PAPERS_ONLY_AFTER else ())
