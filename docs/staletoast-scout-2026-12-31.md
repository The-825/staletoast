# Scout round: parallel helpers, delegation in the field, skill libraries and debate

December 31, 2026. Four papers were appraised and added as C-498 to C-501. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores. The reviewer's ratings are saved with the [scored papers](staletoast-scored-papers.md), marked as one scorer. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-498 | [When Are Parallel Subagents Effective for Coding?, arXiv 2611.33893v1](https://arxiv.org/abs/2611.33893v1) | `cost-and-coordination-burden` | BQ-26, BQ-27 and BQ-38 |
| C-499 | [Do AI Agent Teams Earn Their Keep?, arXiv 2612.09314v1](https://arxiv.org/abs/2612.09314v1) | `human-oversight` | BQ-14 and BQ-26 |
| C-500 | [When Skill Libraries Help Coding Agents, arXiv 2612.26833v1](https://arxiv.org/abs/2612.26833v1) | `evaluation-and-evidence` | BQ-23 and BQ-25 |
| C-501 | [Does Multi-Agent Debate Beat Sampling?, arXiv 2612.04570v1](https://arxiv.org/abs/2612.04570v1) | `deliberation-and-dissent` | BQ-26 and BQ-33 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it.

- C-498 compares one agent with a team at equal money as well as on equal tasks, and repeats its runs. It is kept for showing how much a single run can mislead.
- C-499 uses real coding logs, where nobody was assigned to delegate. It is kept because it separates failure reports from corrections. It cites C-498.
- C-500 runs each task once per setup. It is kept because it records whether a skill was opened and followed, not only whether the task was solved.
- C-501 has one author and uses questions with fixed answers. It is kept because it shows how reading errors can create or hide a gain.

Each paper's abstract page was checked on December 31, 2026. Each listed one version, v1. C-499 and C-500 were read in full. C-501 was read in full except a short stretch at the start of its first appendix. For C-498 the article was read, with the appendix parts on scoring, exclusions and the first research question. Its remaining task tables, run traces and prompts were not read.

## Searches

No new search was run by hand. The papers came from `latest.md` and `bank.json` on the `intake-leads` branch, dated December 30, 2026. The bank held 1,761 repositories and 514 papers that are not in the catalog, and the list reported no failed search.

## Not selected

These papers were seen by abstract, are absent from the corpus and were not appraised: arXiv 2612.31933, 2612.42782, 2612.05529, 2612.04471, 2612.22284 and 2612.38409. They stay leads.

## Settling

An independent reviewer read all four papers before opening these records, and its [review](staletoast-independent-reviews/2026-12-31.json) is finished. It found three errors, two in C-498 and one in C-499, all in the appraisals and none in the ledger. The first version of each row is in commit e70f1b9. The scout checked each error against the paper before correcting it:

| Record | Reviewer's point | Change |
| --- | --- | --- |
| C-498 | The two-run average of 2.2 points, its cost and the 10 of 30 sign changes come from ProgramBench, not NL2Repo | Corrected. Both benchmarks are named |
| C-498 | The median of 20 files against 1 holds for the oldest model only. The newest wrote 26 against 21 | Corrected |
| C-499 | The rise after edits to files that sessions do not load was 0.8, about half of the 1.5 after instruction edits, and cannot be told apart from zero | Corrected. Both figures and their standard errors are given |
| C-498 | Missing: fresh sessions against resumed ones, the results of the smaller repeat and a 22.3-point loss with another model | Added to the appraisal |
| C-499 | Missing: how strong an unmeasured difference would have to be to remove the gap, and that the dataset needs a sign-in | Added to the appraisal, the second as found by the reviewer |
| C-500 | Missing: agents without a library got no matching instruction | Added to both |
| C-500 | The Zenodo page is public, with one setting's task results missing | Added to the appraisal, as opened by the reviewer |

The reviewer's other points were left out because the records already cover them or they do not bear on the design questions. The reviewer listed three slips in its own reading and left the reading as committed. No reading of a finding was left in dispute, and the scout changed no rating.

The score files use fixed words for how much was read. All four are saved as full text and appendices, because the reviewer read every page. Codex has not scored these papers yet.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the scout did not open the code and data the papers link to. The reviewer opened two pages, for C-499 and C-500.
- The scout did not read part of C-498's appendix. The reviewer read all of it.
- No older record was read in this round. Four were settled separately on the same day.
- The independent reviewer is from the same model family as the scout, so the two can share blind spots.

No upstream code was run, no source dependency was installed and no author was contacted.
