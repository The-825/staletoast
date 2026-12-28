# Scout round: outdated instruction files, approvals, second checks and stalled runs

December 28, 2026. Four papers were appraised and added as C-486 to C-489. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores, so there are no scorecards here. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-486 | [Stale Instruction Files Override the Code, arXiv 2610.30571v1](https://arxiv.org/abs/2610.30571v1) | `memory-and-correction` | BQ-29 and BQ-32 |
| C-487 | [Who Approved This?, arXiv 2610.28683v1](https://arxiv.org/abs/2610.28683v1) | `authority` | BQ-10 and BQ-15 |
| C-488 | [Choosing the Second Check, arXiv 2612.13974v1](https://arxiv.org/abs/2612.13974v1) | `cost-and-coordination-burden` | BQ-33 and BQ-21 |
| C-489 | [Livelock in the Agent Harness, arXiv 2612.09306v1](https://arxiv.org/abs/2612.09306v1) | `security-and-containment` | BQ-06 and BQ-12 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it.

- C-486 and C-483 ask nearly the same question and report different results on the sentence telling an agent to trust the code. Their tasks differ, and neither tests a correct file against outdated code.
- C-487 is one company's account by the person whose approvals it studies. It is useful for the gap it describes, not as a rate.
- C-488 is a proposal with a simulation. It is kept because it says what a test of BQ-33 would need to measure, not as evidence that the method works.
- C-489 covers a hostile helper. An honest helper that never reaches the cutoff would stall a run the same way, but the paper does not test that.

Each paper's abstract page was checked on December 28, 2026. Each listed one version, v1. All four were read in full, with their appendices.

## Searches

No new search was run by hand. The papers came from `latest.md` and `bank.json` on the `intake-leads` branch, dated December 27, 2026, and from the December 25 log, which named 2610.30571 as the first to read next. The bank held 1,591 repositories and 469 papers that are not in the catalog, and the list reported no failed search.

## Not selected

These papers were seen, are absent from the corpus and were not appraised: arXiv 2612.09314, 2612.41276, 2611.09802, 2612.07908, 2612.04570, 2612.33038, 2612.26833, 2612.31933, 2612.39205, 2610.31715 and 2611.33893. They stay leads.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the code and data the papers link to were not opened.
- The queue of automated screens awaiting appraisal was not reduced.
- No independent reviewer had read these appraisals when this log was written.

No upstream code was run, no source dependency was installed and no author was contacted.
