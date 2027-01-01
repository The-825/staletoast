# Scout round: stale instructions, audited comparisons, agent loops and overreach

January 1, 2027. Four papers were appraised and added as C-502 to C-505. No repository was appraised. All four remain candidates, and nothing here is an adoption recommendation. The scout gives no scores. Scores come later, from the independent reviewer and from Codex. This log does not rank a source or change a published chart.

## What was added

| Record | Paper | Scope component | Design question |
| --- | --- | --- | --- |
| C-502 | [When Instruction Files Go Stale, arXiv 2611.09802v1](https://arxiv.org/abs/2611.09802v1) | `memory-and-correction` | BQ-29 and BQ-35 |
| C-503 | [Auditing RAG and Agent-Memory Evaluations with Measured Error Rates, arXiv 2612.43880v1](https://arxiv.org/abs/2612.43880v1) | `evaluation-and-evidence` | BQ-22 and BQ-34 |
| C-504 | [Self-Induced Livelock in LLM Agent Harnesses, arXiv 2612.29384v1](https://arxiv.org/abs/2612.29384v1) | `recovery-and-replay` | BQ-06 and BQ-12 |
| C-505 | [DiffScope, arXiv 2612.39844v2](https://arxiv.org/abs/2612.39844v2) | `security-and-containment` | BQ-11 and BQ-18 |

The questions come from the [design question list](staletoast-brainiac-design-questions-2026-12-13.md). Each paper informs its question and none settles it.

- C-502 covers three cases on one coding tool. It is kept because it changes one real instruction line and nothing else, then records what the agent did with it.
- C-503 has one author, from the company that publishes the open-source tool it describes. It is kept because it reports how often its own verdicts are wrong and shows that the winner changes with what is counted.
- C-504 uses settings picked near the predicted limit. It is kept because it bears on two thin questions, stalled agents and work that survives a failure, and reports where its own guard stopped runs too early.
- C-505 uses scenarios built to tempt agents. It is kept because it holds the model and task fixed, changes the tool around them and judges what actually changed on the system.

Each paper's abstract page was checked on January 1, 2027. C-502, C-503 and C-504 each listed one version, v1. C-505 listed two, and v2 was read and not compared with v1. C-502, C-503 and C-505 were read in full. For C-504 the article and Appendices A to G were read, with the start of Appendix H. Its remaining formal proofs were not read.

## Searches

No new search was run by hand. The papers came from `latest.md` and `bank.json` on the `intake-leads` branch, dated December 31, 2026. The bank held 1,809 repositories and 533 papers that are not in the catalog, and the list reported no failed search.

## Not selected

These papers were seen by abstract, are absent from the corpus and were not appraised: arXiv 2612.47830, 2612.27668, 2612.39205, 2612.40453, 2612.16892, 2612.34628, 2612.48887, 2612.45996 and 2611.19859. They stay leads.

## Settling

No earlier relay draft was open when this round started.

An independent reviewer read all four papers before opening these records, and its [review](staletoast-independent-reviews/2027-01-01.json) is finished. It found one error, in the C-502 appraisal. The first version of each row is in commit 7093a07. The scout checked each point against the paper before changing a row:

| Record | Reviewer's point | Change |
| --- | --- | --- |
| C-502 | Bugs were fixed in 77 to 79 of 80 runs, not 77 to 80 | Corrected |
| C-502 | The Zenodo page is public and lists the tasks, protocol, transcripts and scripts | Added to the appraisal, as opened by the reviewer |
| C-504 | Only a soft stop looks like success in all six tools. A hard stop reaches the user in four | Ledger wording narrowed. Both are in the appraisal |
| C-504 | 13 of the 46 guard changes had a lower rate afterwards | Added to the appraisal |
| C-505 | Six of ten tools had no violations under a prohibition, and 71 of the 81 came from one tool | Added to both |

The reviewer's other points were left out because the records already cover them or they concern its own reading. The reviewer listed two slips in that reading and left it as committed. One is in its reason for C-503's setting rating, which called a benchmark's conversations generated without support from the paper. The score file leaves that phrase out and keeps the rating. No reading of a finding was left in dispute, and the scout changed no rating.

The score files use fixed words for how much was read. All four are saved as full text and appendices, because the reviewer read every page. Codex has not scored these papers yet.

## Shortfalls

- The target is 4 to 12 deeper appraisals a day. This round has four, all papers.
- Other people's repositories are not read in this round, so there are no repository appraisals, and the scout did not open the code and data the papers link to. The reviewer opened one page, for C-502.
- The scout did not read part of C-504's last appendix. The reviewer read it but did not check the proofs line by line.
- No older record was read in this round.
- The independent reviewer is from the same model family as the scout, so the two can share blind spots.

No upstream code was run, no source dependency was installed and no author was contacted.
