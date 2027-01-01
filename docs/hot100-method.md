# How the Hot 100 judges

StaleToast keeps two charts, one for research and one for repositories. Each is a ranking, not a search result. Stars, freshness and popularity are never inputs. This page says what the two rating systems are, how research feeds the repository rubric, and where every change is recorded.

**Status, 2026-12-04.** The weekly charts rank on these rubrics from the 2026-12-04 edition (`collaborative-intelligence-v2`). Earlier editions keep their editorial order and are not re-scored. Movement is shown only between editions judged the same way, so the first judged edition shows no movement.

**Update, 2026-12-26.** Papers are now also [scored on four questions](staletoast-paper-scoring.md) by two scorers who read them, and the results are in [scored papers](staletoast-scored-papers.md). Those scores do not rank the weekly chart yet. The research chart keeps `research-evidence-v1` until enough papers have both scores and the owner approves the change.

## Two rating systems

Papers and repositories answer different questions, so they are rated differently.

**Repositories** are rated on the collaborative-intelligence rubric in `site/collaboration_rubric.py`. Seven dimensions, each 0 to 4 with a stated evidence basis: human goals and direction, delegated authority and consent, coordination, idea into action, outcomes and learning, strength of evidence, and distinct contribution. Points are weight times rating divided by four.

**Research** is rated on the evidence rubric in `site/research_rubric.py` (`research-evidence-v1`). It asks how much a study should move what we believe about people and AI working together. It uses only what the catalog already records, so it reads no new evidence. A record with no recorded design, directness, horizon or read depth stays unranked.

| Dimension | Weight | What earns the top rating |
| --- | ---: | --- |
| Study design | 30 | Randomized, preregistered, staggered-rollout or pooled design. Model-only experiments stop at benchmark level |
| Directness | 25 | People and AI agents on the workflows this chart is about |
| Observed horizon | 15 | Longitudinal follow-up |
| How closely we read it | 15 | Selected full-text read with page or table references |
| Independent corroboration | 15 | Eighteen or more other source families bear on its thinnest claim |

Rigor is credited, direction is not. A careful null or negative study scores the same as a careful positive one.

These weights are opinionated. They are a judgment about what makes a study worth acting on, shown in full so anyone can disagree with them.

## How each chart ranks today

**Research** ranks by `research-evidence-v1` points. Ties share a rank group and break on design, directness, depth, then the stable source ID. A record with no recorded design, directness, horizon or read depth is not ranked, and is listed as not yet judged.

**Repositories are not judged for now.** Since the 2026-12-31 edition the repository chart repeats the 2026-12-04 one, with the points it had then, until the scoring questions pass a blind test on repositories (D-17). The rules below apply to the editions that judge them.

**Repositories** rank by points earned so far. A hand scorecard counts when it is pinned to the current source commit. Otherwise the card is derived from the recorded README mechanism codes. A hand rating beats the README rating for its own dimension, including a lower one, and a dimension the hand card leaves unread keeps its README rating. Visible or partial earns 1 of 4 on its dimension, a checked absence earns 0, and an all-unknown dimension stays not yet read. Direction and contribution are never derived. The most a README-only repository can earn is 20.25 of 100, so scores are low and tied by design until the code is read. Ties break on README breadth (visible counts 2, partial counts 1 across the 11 recorded mechanisms), then share a rank group. Reading the code and writing a pinned scorecard is how a repository climbs.

Both rankings depend on the weights above. The December 4, 2026 edition used the earlier weights (20, 15, 15, 15, 15, 15, 5). The current weights (coordination 18, direction 14, authority 17, execution 12, outcomes 23, evidence 11, contribution 5) were approved on December 5, 2026 and apply from the next weekly edition. A proposed change is not applied until it carries an approval record.

## How research feeds the repository rubric

The repository rubric's weights started as editorial numbers. The research chart now proposes changes to them in the open.

1. Each graded research record has points from the evidence rubric.
2. Each research claim maps to the one repository-rubric dimension it bears on most (`docs/staletoast-claim-dimensions.json`, with a reason for every claim).
3. A record's points are split across its claims. Summed per dimension, that is the research share.
4. A dimension's proposed weight is halfway between its current weight and its research share of the 95 movable points. Contribution stays at 5.

Run `python scripts/rubric_weights.py --date YYYY-MM-DD` to see the proposal next to the current weights. A proposal changes nothing. A new version goes live only when its entry in `docs/staletoast-rubric-weights.json` carries an approval record and `collaboration_rubric.py` matches it. A test fails if the live weights drift from the latest approved version.

## Change log

[The rubric change log](staletoast-rubric-changelog.md) lists every version, its weights, the research share behind each dimension and the records that contributed most. It is generated from the weights file.

## What this does not claim

The research share counts how much graded evidence bears on a dimension. It does not say the dimension matters more in every workflow. The claim map is an editorial choice and the first thing to challenge. Weights are re-proposed as the catalog grows, and an approved version stays fixed until a newer one is approved.
