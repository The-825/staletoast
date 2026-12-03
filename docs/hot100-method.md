# How the Hot 100 judges

StaleToast keeps two charts, one for research and one for repositories. Each is a ranking, not a search result. Stars, freshness and popularity are never inputs. This page says what the two rating systems are, how research feeds the repository rubric, and where every change is recorded.

**Status, 2026-12-03.** The two rating systems and the research-to-rubric link are built and tested. The weekly charts still use the earlier review-priority order. The weekly command refuses to publish a rubric edition until each chart has 100 complete scorecards (all seven ratings, evidence pinned). No repository has one yet, so the weekly edition has not run since 2026-11-23. Nothing below changes a published chart until an edition adopts it.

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
