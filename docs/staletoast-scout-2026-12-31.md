# Scout round: parallel helpers, delegation in the field, skill libraries and debate

December 31, 2026. Four papers were appraised and added as C-498 to C-501. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores. This log does not rank a source or change a published chart.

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

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the scout did not open the code and data the papers link to.
- Part of C-498's appendix was not read, so a check reported only there could be missing from its record.
- The queue of older records waiting for a deeper reading was not reduced in this round.
- The independent reviewer is from the same model family as the scout, so the two can share blind spots.

No upstream code was run, no source dependency was installed and no author was contacted.
