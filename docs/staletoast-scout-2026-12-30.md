# Scout round: hidden agent work, helper security, stale docs and message records

December 30, 2026. Four papers were appraised and added as C-494 to C-497. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores. The reviewer's ratings are saved with the [scored papers](staletoast-scored-papers.md), marked as one scorer. This log does not rank a source or change a published chart.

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

## Settling

An independent reviewer read all four papers before opening these records, and its [review](staletoast-independent-reviews/2026-12-30.json) is finished. It found one factual error, in C-496. The first version of each row is in commit 26120ac. The scout checked each point against the paper before making these changes:

| Record | Reviewer's point | Change |
| --- | --- | --- |
| C-496 | The ledger said all the tests were Python bug fixes. That holds for the main experiment. The repair test used a separate benchmark, Multi-SWE-bench Flash | Corrected in the ledger, and the benchmark is named in both |
| C-496 | Missing: the repair test has no plain retry to compare with | Added to both |
| C-496 | Missing: real stale docs cost less in the pilot, and failed runs used more tokens | Added to the appraisal. The paper warns that the code around the docs changed too |
| C-494 | Five results fail the correction across all 42 tests, not only the three adoption ones | Clarified in the appraisal |
| C-494 | The registration of the retest is public | Added to the appraisal, as opened by the reviewer |
| C-495 | The code and outcome records are public, though the attack texts are not | Added to both |
| C-495 | Missing: the size of the drop when the main agent could also do the work | Added to the appraisal |
| C-497 | Missing: a comparison with a single agent found no clear difference | Added to both. The appraisal adds that the test was too small to show a modest one |
| C-497 | Missing: a gain from two reviewers did not repeat | Added to the appraisal |
| C-497 | The data page is public at version 1.0.1 | Added to the appraisal, as opened by the reviewer |

The field study's token share and cost, which only the reviewer noted, were left out because they do not bear on the design questions. Points that only the scout had were left as they were.

The score files use fixed words for how much was read. C-494 is saved as full text without appendices, because the reviewer read its main text and only part of its supplement. The other three are saved as full text. The scout changed no rating.

After settling, Codex's code review of the pull request pointed out that the reviewer had rated C-495's code and data without opening a GitHub repository the paper links. The scoring guide asks for `unknown` in that case. The reviewer agreed and corrected its own rating in commit 129e4da, where the first one is still visible. The same check led it to open the rest of C-494's registrations and update that evidence, with no change to the rating. Both score files link to that commit.

No reading of a finding was left in dispute. The reviewer is from the same model family as the scout, so the two can share blind spots.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the scout did not open the code and data the papers link to.
- Most of C-494's supplement was not read, so a check reported only there could be missing from its record.
- The queue of automated screens awaiting appraisal was not reduced.
- The reviewer is from the same model family as the scout. No scorer from another family has rated these four papers yet.

No upstream code was run, no source dependency was installed and no author was contacted.
