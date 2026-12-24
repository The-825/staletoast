# Scout round: correction rules, handoffs and supervision cost

December 24, 2026. This is the first intake round since C-477 and R-1172 were recorded. Four papers were appraised and added as C-478 to C-481. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-478 | [Lessons Outlive Their Failures, arXiv 2610.32578v1](https://arxiv.org/abs/2610.32578v1) | `learning-from-operation` | BQ-03 and BQ-23 |
| C-479 | [What Survives Preregistered Testing in Multi-Agent Handoffs?, arXiv 2612.04274v1](https://arxiv.org/abs/2612.04274v1) | `cost-and-coordination-burden` | BQ-01 and BQ-06 |
| C-480 | [Who Said That?, arXiv 2612.13980v1](https://arxiv.org/abs/2612.13980v1) | `authority-and-handoff` | BQ-05 |
| C-481 | [Developers as Managers of AI Agents, arXiv 2610.33588v1](https://arxiv.org/abs/2610.33588v1) | `cost-and-coordination-burden` | BQ-07 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it. C-479 did not pass work between different vendors' models, so the central case in BQ-01 is still open. C-478 is one person's repository, so BQ-03 now has a first source and still lacks a controlled comparison.

Each paper's abstract page was checked on December 24, 2026. Each listed one version, v1. The appraisals name the sections that were not read in full.

## Searches

Three searches of a paper index, limited to work from September 1, 2026, returned 15 results each:

1. LLM agents learning rules from repeated user corrections: when does persistent feedback help or hurt
2. handoff between different LLM model families continuing a task from a shared record
3. human supervision burden, interruptions and trust calibration when directing multiple AI coding agents user study

Four GitHub repository searches ran on the same day:

| Search | Results listed |
| --- | ---: |
| agent handoff, created after December 1, 2026 | 12 |
| agent memory rules corrections, created after October 1 and updated after December 15, 2026 | 6 |
| multi-agent recovery lease heartbeat, created after October 15, 2026 | 0 |
| human approval gate agents, created after November 15, 2026 | 12 |

## Not selected

These papers appeared in the searches, were absent from the corpus and were not appraised: arXiv 2610.27406, 2611.10058, 2611.08644, 2612.06827 and 2612.38409. They stay leads for a later round. 2610.27406, on when more memory makes agents worse, is the first to read next because it bears on the same question as C-478.

These repositories are leads known only from search metadata. None was opened: `Benjmhart/agent-refresh`, `inboxpraveen/relock`, `agentrail-co/software-factory` and `RK905/baton`.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Repository code could not be read from the session that ran this round, so there are no repository appraisals.
- The queue of 1,042 automated screens awaiting appraisal was not reduced.
- The four scorecards name an arXiv version and no content digest. The current rubric treats such cards as unbound, so they stay provisional for ranking until a digest is recorded. C-473, C-474, C-475 and C-477 are in the same position.
- No independent reviewer had read these appraisals or ratings when this log was written.

No upstream code was run, no source dependency was installed and no author was contacted.
