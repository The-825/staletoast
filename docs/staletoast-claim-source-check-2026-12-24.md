# Claim source check: CI-001, CI-002 and CI-016

December 24, 2026. Three claims in the [claim register](collaborative-intelligence-claim-register.md) had never been checked beyond source pages and abstracts. This record reads each claim's strongest supporting and strongest contrary sources and says what holds. It gives no scores, adds no catalog source, and changes no chart or export.

## Result

| Claim | Does it hold? | What limits it | Validity |
| --- | --- | --- | --- |
| CI-001, benefit is conditional | Yes | The right baseline depends on whether anyone could work alone in that setting | moderate |
| CI-002, evaluate stages and workflow | The core point holds: one final measure can miss what happened inside | One source measures who did the writing. None covers selection, review, correction and closeout, or different owners across the full list | low |
| CI-016, more agents are not a general advantage | Yes, as "it depends on the task" | The equal-cost half of the claim is a requirement we set, not something these papers cleanly tested. Simple voting did improve accuracy, at more cost | low |

Validity here answers the method's question: how credible is the reviewed design for this exact claim? The same standard applies to all three: a claim is marked `low` when the sources read support its direction but none tests its exact wording. It covers only the sources read below. The other sources linked to each claim remain `screened`.

## What was read

Every paper was read on December 24, 2026 from the arXiv PDF of the version named. "Main text" means the abstract through the conclusion, including methods, results and stated limits.

| Source | Version | Read | Not read |
| --- | --- | --- | --- |
| 005, Bansal et al. | arXiv 2006.14779v3 | Main text | Appendix |
| 010, Vaccaro et al. | arXiv 2405.06087v2 | Main text, methods, robustness checks, most supplementary results | Supplementary methods, forest plots, the journal's typeset version |
| 017, Ju and Aral | arXiv 2503.18238v4 | Main text | Appendices |
| 022, Becker et al. (METR) | arXiv 2507.09089v2 | Main text and the estimation appendix | Most of the factor-analysis appendix |
| 024, Kim et al. | arXiv 2512.08296v3 | Main text | Appendices |
| 030, Ma et al. (AgentBoard) | arXiv 2401.13178v2 | Main text | Appendices |
| 087, Du et al. | arXiv 2305.14325v1 | Main text | Most of the appendix |
| Li et al., [More Agents Is All You Need](https://arxiv.org/abs/2402.05120v2) | arXiv 2402.05120v2 | Main text | Appendices |
| Uesato et al., [process- and outcome-based feedback](https://arxiv.org/abs/2211.14275v1) | arXiv 2211.14275v1 | Main text | Appendices |
| METR, [February 2026 update](https://metr.org/blog/2026-02-24-uplift-update/) | Web page, February 24, 2026 | Through a page-reading tool's extract | The page itself, first hand |

The last three are not in the research ledger. They are leads cited here, not catalogued sources. No data was reanalyzed and no code was run.

## CI-001: collaboration benefit is conditional

**Strongest support, 010.** A preregistered meta-analysis of 106 experiments and 370 effect sizes, published January 2020 to June 2023. Human-AI combinations did worse than the better of the human or the AI alone (g = -0.23, 95% CI -0.39 to -0.07). They did better than the human alone (g = 0.64, 0.53 to 0.74), though the authors found signs of publication bias in that second comparison and not in the first. When the human was better alone, combining helped (0.46). When the AI was better alone, it hurt (-0.54). The result survived outlier removal, clustering by paper and leaving out one study at a time.

**Its limits.** Results vary widely between studies (I² 97.7%). Only 34 of 370 effects come from creation tasks, where the estimate is positive but not distinguishable from zero (0.19, -0.09 to 0.48). By year, estimates were clearly negative for 2020 and 2021 and close to zero for 2022 and 2023. In more than 95% of the systems a human made the final decision after seeing AI input, so other ways of dividing the work are barely tested. None of it covers current agents.

**Strongest results against a blanket reading.** The register lists 005 and 022 as contrary or limiting. Neither contradicts the rule. One shows collaboration can beat the best baseline, and the other shows it can lose to the usual way of working.

- **005.** Three crowdsourced experiments chose items so the AI and the human were about equally accurate. Every team condition beat both. For beer reviews with confidence shown: team 0.89, AI 0.84, people alone 0.82. This shows a real benefit, under conditions set up to allow one. Explanations added nothing significant over showing the AI's confidence, and made people more likely to accept the AI's answer whether it was right or wrong.
- **022.** A randomized trial with 16 experienced developers and 246 tasks in repositories they knew well. Allowing early-2025 AI tools made tasks take 19% longer, while developers believed they had been about 20% faster. Time was self-reported, developers knew which condition they were in, and there was no AI-alone condition. The authors warn against generalizing. METR's later update reports -18% time for returning developers (CI -38% to +9%) and -4% for new ones (-15% to +9%). Both include zero, and METR calls the data very weak evidence of size because developers avoided working without AI. So the slowdown should not be quoted as current.

**What changes.** The claim stands: the sign depends on the task, the people and the tools. One boundary is added. The authors of 010 say comparing with the human alone is legitimate where full automation is ruled out for legal, ethical or safety reasons. "Best relevant baseline" therefore has to name which options were really available.

**Why moderate.** Unlike the other two claims, this one has a direct test: 010 compares combinations with the best single option. But the synthesis rests on very mixed underlying studies, mostly short decision tasks and tools older than the ones now in use.

## CI-002: evaluate stages and workflow

**Strongest support, 017.** 2,234 people were randomly paired with a person or an AI agent and made 11,024 ads. Human-AI teams wrote better text and chose worse images. In a field test on X, no significant overall difference appeared in cost per click, click-through or view time. The authors' follow-up analysis found a small gain in clicks and view time running through the better text, which the overall comparison did not show.

**Its limits.** Team type was randomized. Communication style, delegation and recognition were not, and the authors call those paths correlational. There was no person-working-alone condition, and 83 human-human sessions were dropped after a partner left, which could only affect that arm. The gain in clicks that runs through better text is small, about 1%. The paths through image quality were close to zero for clicks and view time, so the field data do not show two effects cancelling out. Text and image quality are parts of the output, not stages of the work.

**What it does measure about the process.** The paper logs messages, direct edits and the share of the writing done by the partner. That share was 58% in human-AI teams and 50% in human-human teams, and the authors describe the pattern as task handoff. So one stage, producing the text, was tracked by who did it.

**More support, 030.** AgentBoard scores progress toward a goal as well as success. Two models with success rates of 2.1% and 3.9% had progress rates of 18.9% and 24.6%. The measure tracked human judgment closely (correlation above 0.95), but the judges were the paper's own authors, subgoals were hand labeled, and the environments were mostly simulated. It shows that stage measures separate models. It does not show that using them fixes anything.

**Support on measurement, and a limit on cost: Uesato et al.** The register listed no limiting source for this claim. This one trains models on grade-school math using feedback on either the final answer or each reasoning step.

| Training | Final-answer error | Reasoning error among correct answers |
| --- | ---: | ---: |
| Outcome feedback, no reward model | 23.5% | 19.8% |
| Process feedback, no reward model | 22.3% | 11.4% |
| Outcome feedback, outcome-trained reward model picks the answer | 16.6% | 12.4% |
| Process feedback, outcome-trained reward model picks the answer | 14.8% | 4.4% |
| Process feedback, process-trained reward model picks the answer | 14.1% | 3.5% |
| Outcome-trained reward model used in training and to pick the answer | 13.8% | 5.5% |

Final accuracy was close with either kind of feedback, with far less labeling for outcome feedback. Reasoning errors were much higher under the simpler outcome methods, but an outcome-trained reward model closed much of that gap. The authors warn this may be special to math, where wrong steps rarely reach a right answer. They suggest outcome feedback for work with a reliable and complete final check, and process feedback for the rest. It is one dataset and one base model, with wide disagreement between raters, and it is about training models, not running teams.

**What changes.** The measurement half of the claim is supported: similar final results hid different reasoning errors in one study and different ways of working in another. The small gain in final accuracy is not evidence against measuring stages, because the claim never says that measuring them improves the result. It bears on a separate question, which is cost. Whether stage checks are worth their cost where a complete, reliable final check exists is open, and the one study read here suggests the gain in final accuracy may be small.

**Why low.** The word covers the full wording, not the measurement half. The claim names generation, selection, review, correction, handoff and closeout, each with possibly different owners. Only 017 tracks who did part of the work, and only for writing the text. None of the three covers the full list, and two involve no collaboration.

## CI-016: more agents are not a general advantage

**Strongest support, 024.** 260 configurations across six agent benchmarks, five architectures and three model families. The average change from adding agents was about zero (-0.3%), with a very wide spread. Centralized agents gained 80.8% on a finance task that splits into parallel parts. Every multi-agent design lost 39% to 70% on a step-by-step planning task. Successes per 1,000 tokens were 67.7 for one agent and 13.6 to 42.4 for the multi-agent designs.

**Its limits.**

- **Cost was not cleanly equal.** The paper says total reasoning tokens were matched. It also reports 58% to 515% overhead and 1.6 to 6.2 times the token budget at matched performance.
- **The "stop adding agents above this baseline" rule is weak.** The term that expresses it, baseline accuracy times number of agents, does not survive the paper's own cluster-robust test. The surviving term is the baseline's main effect. Do not turn it into a threshold.
- **Two of the six benchmarks are small.** SWE-bench Verified and Terminal-Bench used 20 tasks each.
- **Prediction is modest.** The full model explains 37% of variance in cross-validation, against 36% for a simple four-parameter model. It predicts poorly on a benchmark it has not seen. In the paper's favor, it picks the best architecture for 87% of held-out configurations within the same benchmarks, and the authors report a 94% match for their threshold on the two small benchmarks.

**Strongest contrary, Li et al.** Asking the same model many times and taking the majority answer improved every model and task in the main results table. With up to 40 samples, grade-school math rose 12 to 24 points. In a second table, voting alone also beat chain-of-thought, debate and reflection in most cases. Cost rises in step with the samples, the main comparison is with a single query, and none of the comparisons is equal-cost. The agents do not coordinate and the tasks are single questions.

**Contrary-leaning, 087.** The register counted this paper as support. On its face it reports gains: three agents debating for two rounds beat one agent on all six tasks. Three of the tasks also have a plain majority vote to compare with:

| Task | One agent | Majority vote | Debate |
| --- | ---: | ---: | ---: |
| Arithmetic | 67.0 ± 4.7 | 69.0 ± 4.6 | 81.8 ± 2.3 |
| Grade-school math | 77.0 ± 4.2 | 81.0 ± 3.9 | 85.0 ± 3.5 |
| Chess move quality | 91.4 ± 10.6 | 102.2 ± 6.2 | 122.9 ± 7.6 |

Debate is clearly ahead of voting on two, and the margins overlap on grade-school math. Voting used the same number of agents but not debate's extra round, so cost was not equal. The authors note that debaters can agree confidently on a wrong answer. It now sits under contrary or limiting evidence. Its CI-017 link is unchanged.

**What changes.** "Not a general advantage" holds. "Agents do not help" would be wrong: independent attempts plus a vote can buy accuracy where answers can be compared with each other, if the extra cost is worth it. Coordinated agents helped most where the work splits cleanly, and debate helped on some short reasoning tasks.

**Why low.** The claim asks for a task-specific, equal-cost comparison. None of the three papers read provides a clean one, and all are benchmarks. The direction is better supported than the exact wording.

## Differences found between the ledger and the versions read

The ledger rows are left as they are. These are notes for a later correction, not silent edits.

- **024.** The row describes 180 configurations, four benchmarks and the linked Google Research post. arXiv v3 reports 260 configurations and six benchmarks. The 39% to 70% planning loss is the same.
- **017.** The row says the v4 abstract does not restate that overall campaign results were similar. The v4 main text does. The v4 main text does not report the v1 trait-pairing result.
- **005.** The row says "some complementary performance". The paper reports it in every team condition, on items selected so that it was possible.

## Limits of this check

One agent did the reading and the write-up. A second agent of the same model family (Claude) read the papers first, wrote its own notes, then checked this record. It found two factual errors and several missing limits, all corrected here, and it questioned rating CI-002 above CI-016 when neither has a source testing its exact wording. CI-002 was lowered to match. It could not check the METR update. Codex, from a different model family, then reviewed the pull request. It pointed out that 017 measures delegation, and that the first draft held CI-002 to a benefit the claim does not state. Both are corrected here. The validity words are judgments about these sources, not measurements. The search for contrary evidence was targeted, not systematic, so a stronger contrary paper may exist. The remaining claims, CI-003 to CI-015 and CI-017, are still not fully appraised.
