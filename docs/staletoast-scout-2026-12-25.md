# Scout round: stored lessons, outdated facts, added agents and briefs

December 25, 2026. This is the second round of the daily relay's sources, after C-478 to C-481. Four papers were appraised and added as C-482 to C-485. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. Scoring is off while the rubric is rebuilt, so there are no scorecards. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-482 | [More Memory, Worse Agents, arXiv 2610.27406v1](https://arxiv.org/abs/2610.27406v1) | `learning-from-operation` | BQ-03 and BQ-35 |
| C-483 | [Same Stale Fact, Different Carrier, arXiv 2612.33355v1](https://arxiv.org/abs/2612.33355v1) | `memory-and-correction` | BQ-29 and BQ-32 |
| C-484 | [What Do Additional Agents Buy?, arXiv 2612.28759v1](https://arxiv.org/abs/2612.28759v1) | `cost-and-coordination-burden` | BQ-38 |
| C-485 | [Less Effort, More Gains, arXiv 2612.18539v1](https://arxiv.org/abs/2612.18539v1) | `cost-and-coordination-burden` | BQ-07 and BQ-13 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it.

- C-482 gives BQ-03 its first controlled comparison, but the lessons were written by the agent, not by a person repeating a correction.
- C-483 has an inconclusive main test. Its secondary result and its count of unreported conflicts are the parts that bear on BQ-29.
- C-484 bears on claim CI-016. It supports the claim in most comparisons and also reports cases where a team won. The claim register was not changed.
- C-485 measures reading and reply effort. It does not measure whether a person can safely rely on the brief, which is the open part of BQ-07.

Each paper's abstract page was checked on December 25, 2026. Each listed one version, v1. C-482, C-483 and C-484 were read in full with their appendices. The prompt tables in Appendix D of C-485 did not render and were not read.

## Searches

No new search was run by hand. The papers came from `latest.md` and `bank.json` on the `intake-leads` branch, dated December 25, 2026, and from the December 24 log, which named 2610.27406 as the first to read next. The bank held 1,436 repositories and 452 papers, and the list reported no failed search.

## Not selected

These papers were seen, are absent from the corpus and were not appraised: arXiv 2610.30571, 2612.26833, 2612.31933, 2612.13974, 2612.04570, 2612.07908, 2612.39205 and 2612.33038. They stay leads. 2610.30571, on outdated instruction files overriding the code, is the first to read next because it asks nearly the same question as C-483.

## Settling

An independent reviewer read all four papers before opening these records, and its [review](staletoast-independent-reviews/2026-12-25.json) is finished. It found no factual error in C-482, C-483 or C-485 and three in C-484. The first version of each row is in commit 91827d0. These changes were made after the comparison:

| Record | Reviewer's point | Change |
| --- | --- | --- |
| C-482 | The cost advantage is small, and the title overstates the result because stored records alone beat no memory | Both added |
| C-482 | The ledger gave the skills test without its size, and its 3-point drop may be noise | Size and missing uncertainty added to the ledger, and the caution to the appraisal |
| C-482 | Missing: records and lessons kept together, the limits of the error audit, the adapted baseline and errors carried through stored records | Added |
| C-483 | The ledger and appraisal gave the main result under different scoring | The ledger now gives both, 12.5 points corrected and 11.1 as first scored |
| C-483 | Most of the secondary measure is searches that never reached a patch, and another paper reports the opposite on the trust-the-code sentence | Both added |
| C-484 | The ledger left out the larger Sonnet 5 check, whose interval excludes zero | Added to the ledger, with the interval in both places |
| C-484 | The appraisal said four models ran on all seven benchmarks | Corrected, and Gemini 3.1 Pro named for the discovery problems |
| C-484 | The appraisal described 90th-percentile latency wrongly | Corrected |
| C-484 | Evidence on both sides was missing: the matched-limit test, the Gemini gap on BBEH, published teams, parallel branches and cells where one agent cost more | Added |
| C-485 | The second simulated user and the coverage of unstated intents were missing | Both added |

No reading of a finding was left in dispute. The reviewer is from the same model family as the scout, so the two can share blind spots.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Repository code could not be read from the session that ran this round, so there are no repository appraisals.
- The queue of automated screens awaiting appraisal was not reduced.
- The first scheduled run of the daily search was due at 13:23 UTC on December 25 and started at 19:22 UTC, about six hours late. This round used the list from the run started by hand the evening before.

No upstream code was run, no source dependency was installed and no author was contacted.
