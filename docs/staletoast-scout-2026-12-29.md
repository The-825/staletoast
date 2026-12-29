# Scout round: automated approval, review sampling, planted checks and debate

December 29, 2026. Four papers were appraised and added as C-490 to C-493. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-490 | [Who Is Watching Now, LLM or Human?, arXiv 2612.36092v1](https://arxiv.org/abs/2612.36092v1) | `authority-and-handoff` | BQ-10 and BQ-31 |
| C-491 | [Audit Starvation, arXiv 2612.41276v1](https://arxiv.org/abs/2612.41276v1) | `evaluation-and-evidence` | BQ-21 and BQ-31 |
| C-492 | [Canaries in the Harness, arXiv 2612.30697v1](https://arxiv.org/abs/2612.30697v1) | `evaluation-and-evidence` | BQ-29 and BQ-32 |
| C-493 | [Consensus Without Verification, arXiv 2612.20577v1](https://arxiv.org/abs/2612.20577v1) | `deliberation-and-dissent` | BQ-33 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it.

- C-490 comes from logs of real work, but developers chose when to turn automatic approval on. It shows what a typed refusal carried, not whether the finished work got worse without it.
- C-491 uses made-up booking tasks and small models. It is kept for the warning that an overall catch rate can hide one kind of mistake nobody reviews.
- C-492 is a preliminary study of one model and reports no significance tests. It is kept because it argues against its own shortcut.
- C-493 uses five copies of one model. It does not test reviewers from different model families, which is what BQ-33 asks about.

Each paper's abstract page was checked on December 29, 2026. Each listed one version, v1. C-490, C-491 and C-492 were read in full, with any appendices. C-493 was read to the end of its arXiv version, which refers to appendices A to D but does not include them.

## Searches

No new search was run by hand. The papers came from `latest.md` and `bank.json` on the `intake-leads` branch, dated December 28, 2026. The bank held 1,665 repositories and 469 papers that are not in the catalog, and the list reported no failed search.

## Not selected

These papers were seen, are absent from the corpus and were not appraised: arXiv 2612.09314, 2612.40629, 2612.40743, 2612.34628, 2612.26833, 2612.33038, 2611.09802 and 2612.31933. They stay leads.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the code and data the papers link to were not opened.
- The queue of automated screens awaiting appraisal was not reduced.
- No independent review of these four records exists yet.

No upstream code was run, no source dependency was installed and no author was contacted.
