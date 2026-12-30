# Scout round: hidden agent work, helper security, stale docs and message records

December 30, 2026. Four papers were appraised and added as C-494 to C-497. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-494 | [Who Verifies the Agent?, arXiv 2612.41889v1](https://arxiv.org/abs/2612.41889v1) | `provenance-and-data-diff` | BQ-10 and BQ-34 |
| C-495 | [Security of Subagent Delegation in Coding Agents, arXiv 2612.41615v1](https://arxiv.org/abs/2612.41615v1) | `security-and-containment` | BQ-05 and BQ-11 |
| C-496 | [Same Code, Different Behavior, arXiv 2612.33345v1](https://arxiv.org/abs/2612.33345v1) | `context-and-knowledge` | BQ-29 |
| C-497 | [Getting a Grip, arXiv 2611.00689v1](https://arxiv.org/abs/2611.00689v1) | `authority-and-handoff` | BQ-10, BQ-26 and BQ-38 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it.

- C-494 measures public projects, not one team. It is kept because it puts a size on counting agent work as a person's, and because the authors report the silent matching error in their own scripts.
- C-495 uses a small simulated project and two models. It is kept because its results differ by model, which argues against one rule for all helpers.
- C-496 chose tasks that every clean run solved, and reports no rerun with unchanged docs. Its drop in solved tasks is best read as an upper guess.
- C-497 was built, run and studied by the same people. It is kept for its record of what a shared message log did not prevent, and for listing its own measuring faults.

Each paper's abstract page was checked on December 30, 2026. Each listed one version, v1. C-495 and C-496 were read in full. C-494 has no HTML version, so the PDF was used. Its article was read in full, along with sections S24 to S28 of its supplement. The rest of the supplement was not read. C-497 was read with its appendices, except the last part of one on an experiment that has not been run.

## Searches

No new search was run by hand. The papers came from `latest.md` and `bank.json` on the `intake-leads` branch, dated December 29, 2026. The bank held 1,718 repositories and 504 papers that are not in the catalog, and the list reported no failed search.

## Not selected

These papers were seen, are absent from the corpus and were not appraised: arXiv 2612.42782, 2612.15607, 2611.33893, 2612.40131, 2612.43932, 2612.07908 and 2612.27668. The last four were seen by title only. They stay leads.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the code and data the papers link to were not opened.
- Most of C-494's supplement was not read, so a check reported only there could be missing from its record.
- The queue of automated screens awaiting appraisal was not reduced.
- No independent review has been done yet.

No upstream code was run, no source dependency was installed and no author was contacted.
