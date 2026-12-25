# Claim source check: CI-004 to CI-008

December 25, 2026. This is the second batch, after [CI-001, CI-002 and CI-016](staletoast-claim-source-check-2026-12-24.md). It reads the strongest supporting and strongest contrary sources found for five more claims in the [claim register](collaborative-intelligence-claim-register.md) and says what holds. It gives no scores, adds no catalog source, and changes no chart or export.

## Result

| Claim | Does it hold? | What limits it | Validity |
| --- | --- | --- | --- |
| CI-004, process has a cost | Yes, as "it can" | Shown for quality and output, not for independence or willingness to engage. In a large trial, one optional step led to more updates and slightly longer discussion | low |
| CI-005, capability is task and context specific | The task half holds | Models also share a strong general factor, so one label is not useless. People, tools and time are not tested together | low |
| CI-006, traces expose hidden failures | Fuller traces help find the cause of a known failure | No source read tests a privacy-minimal trace, and cutting inputs lost much of the gain | low |
| CI-007, authority bound to function | One boundary has support: between analyzing and choosing an action | Nothing read tests five separate boundaries, and the main evidence is about people using automation | low |
| CI-008, evidence expires after change | Yes for model changes, by an amount that varies | The other six kinds of change are not tested in these sources | low |

Validity answers the method's question: how credible is the reviewed design for this exact claim? The standard is the one used in the first batch: a claim is marked `low` when the sources read support its direction but none tests its exact wording. It covers only the sources read. The other sources linked to each claim remain `screened`.

## What was read

Everything was read on December 25, 2026 (UTC). arXiv papers were read from the PDF of the version named. "Main text" means the abstract through the conclusion, including methods, results and stated limits. Three journal or conference papers could only be opened through a page-reading tool that returned the first part word for word and cut the rest. For those, the table says how much was seen.

| Source | Version | Read | Not read |
| --- | --- | --- | --- |
| 011, Farach et al. | arXiv 2604.08678v2 | Main text | Appendices |
| 020, Dell'Acqua et al. | Organization Science, online March 11, 2026 | First third, from the abstract into the results for tasks AI does well, plus the summary table | The rest, including the detailed results for the task AI does badly |
| 028, Chen et al. (TraceElephant) | arXiv 2604.22708v1 | Main text, part of the appendix | Rest of the appendix, the ACL typeset version |
| 040, Bansal et al. | AAAI 2019 | First four fifths, from the abstract to the start of related work | Most of related work, conclusion |
| 063, Onnasch et al. | Human Factors 56(3), 2014 | First two thirds, from the abstract through the results | Most of the discussion |
| Thakkar et al., [LLM feedback on peer reviews](https://arxiv.org/abs/2504.09737v1) | arXiv 2504.09737v1 | Main text | Appendices |
| Ilić and Gignac, [a general factor in language models](https://arxiv.org/abs/2310.11616v3) | arXiv 2310.11616v3 | Main text | Supplement |
| Zhang et al., [Which Agent Causes Task Failures and When?](https://arxiv.org/abs/2505.00212v3) | arXiv 2505.00212v3 | Main text | Appendices |
| Wickens et al., [reply on degree of automation](https://doi.org/10.1177/0018720820901957) | Human Factors 62(4), 2020 | In full, through the page-reading tool | The critique it answers |
| Noyan, [task-scoped agent permissions](https://arxiv.org/abs/2609.15422v1) | arXiv 2609.15422v1 | Main text | Appendices |
| Yu et al., [model updates and relevance judging](https://arxiv.org/abs/2610.09820v1) | arXiv 2610.09820v1 | In full | Nothing |
| Mohanty et al., [What Lies Beneath?](https://arxiv.org/abs/2311.10652v6) | arXiv 2311.10652v6 | Main text | Appendices |

The last seven are not in the research ledger. They are leads cited here, not catalogued sources. No data was reanalyzed and no code was run.

## CI-004: process has a cost

**Strongest support, 011.** 388 employees at one company worked in pairs with an AI assistant. Some pairs had to follow a structured protocol for talking through the work together with the AI. The others used the AI however they liked. On the first task the protocol pairs scored lower, 10.7 against 15.6 out of 22 (difference -4.96, 95% CI -6.71 to -3.20). Fewer of them handed in a document at all: 71 of 97 pairs against 93 of 97. The gap in quality stayed after adjusting for missing documents and for length, though adjusting for length cut it to -3.34.

**Its limits.** Every protocol session was in the afternoon and every free-use session was in the morning, so time of day is mixed in with the protocol. An AI model graded the work, and it favored longer documents. Many pairs reported that they could not carry out the protocol as designed. It is one firm on one day, it was not preregistered, and the authors work for the company that makes the AI tool. The protocol was meant to help people collaborate. It was not a safeguard or a review step. The survey found no difference in how the experience felt or in willingness to use AI again, so this study does not show a loss of willingness to engage. It did not measure loss of independence.

**More support, already read.** The [first batch](staletoast-claim-source-check-2026-12-24.md) read 024, where adding coordinating agents cut results 39% to 70% on a step-by-step planning task. That batch also read 005, where added explanations made people more likely to accept an AI answer whether it was right or wrong.

**Strongest contrary, Thakkar et al.** At a large AI conference, reviewers were randomly chosen to get optional AI feedback on their reviews before submitting them. Among those who got it, 26.6% updated their review, against 9.4% in the comparison group. Reviews, author replies and reviewer replies all got slightly longer. Acceptance rates did not differ reliably. Blinded readers preferred the updated review 89% of the time.

**Its limits.** The 89% comes from 100 examples picked because the reviewer had used much of the feedback, not from the randomized comparison. Length stands in for engagement. Reviewer time was not measured, so a cost could have been missed. Whether the randomized reviews were better was not measured. The step was optional, easy to ignore, and filtered to remove nitpicks. The conference's program chairs are among the authors.

**What changes.** The claim says added process *can* cost something, and that stands. It should not be read as "added process does cost something". In the two studies read here, the step that hurt was required and hard to carry out, and the step that led to more updates was optional, short and filtered. That is a pattern across two very different studies, not a tested cause.

**Why low.** Lower quality and output have direct comparisons behind them, in 011 and 024. But the claim also names independence and willingness to engage, and says this happens even when the step is meant as a safeguard. None of the sources read tests that: 011's protocol was not a safeguard, and willingness did not drop. 005 comes closest on independence, since people followed wrong advice more often, but it tested explanations only. CI-002 was marked `low` in the first batch for the same reason.

## CI-005: capability is task and context specific

**Strongest support, 020.** A preregistered field experiment with 758 consultants using GPT-4 as of April 2023. On 18 tasks the model handled well, people with it finished 12.2% more tasks, worked 25.1% faster and produced better work. On one task chosen to fall outside what the model handled well, people with it were about 19 points less likely to be right: 71% correct with AI alone and 60% with AI plus a short lesson on writing prompts, against 84% without AI. The same lesson went with better work on the tasks AI handled well. The model and the people were of the same kind in both cases, so one label for the model could not have predicted both results.

**Its limits.** Different people did the two kinds of task. The outside task was a single task, picked and tuned in advance to trip the model. That shows such tasks exist, not how common they are. It is one firm, one model and one point in time. It does not compare tool setups or model versions. The detailed results for the outside task were not read word for word, only the abstract and the summary table.

**Strongest contrary, Ilić and Gignac.** Across 591 language models and 12 text benchmarks, models that did well on one test tended to do well on all of them. The average correlation was 0.73, and one general factor explained about 66% of the differences between models. So a single label does carry a lot of information.

**Its limits.** The planned model did not fit the data, and the one reported was found by exploring. One of its fit measures missed the authors' own cutoff. All the tests are short text questions, several from the same benchmark. Many of the models are related to each other, which may push the correlations up. No people, tools, work over time or real tasks are involved.

**What changes.** Both can be true. A general label helps choose between models. It does not say whether a chosen model is safe to rely on for a particular task. The register now carries this as a boundary.

**Why low.** The claim names four things to record: task, people, tools and time. 020 tests the task part. For people, 020 found that lower performers gained the most. For tools and time, Yu et al., read for CI-008 below, found that results shifted with both the model version and the prompt. No source tests all four together, or tests whether recording capability this way leads to better decisions.

## CI-006: traces expose hidden failures

**Strongest support, 028.** 220 labeled failures from three multi-agent systems. A judge looking for the cause did better with the full trace than with only each agent's outputs. It named the right agent 66% of the time against 54%, and the right step 30% against 17%.

**Its limits for this claim.**

- **The full trace was not privacy-minimal.** It held complete prompts, inputs and tool logs. Removing only the inputs dropped the step result to 19%, close to the output-only result. That cuts against a minimal trace, or at least shows that what gets removed matters a great deal.
- **The comparison was not with a final result alone.** The weaker condition still showed every agent's outputs.
- **The judge was told the correct answer to each task.** Without it, the same method on full traces fell to 59% for the agent and 26% for the step. Real failures rarely come with the answer attached.
- **Only failed runs were studied.** It says nothing about problems hidden inside runs that looked successful.
- **Finding the cause is not fixing it.** Repair and recovery were not measured, and seven in ten step-level answers were still wrong.

**Strongest limiting source, Zhang et al.** An earlier benchmark of 184 failures from 127 multi-agent systems, using output logs. The method that was best at naming the agent was right 53.5% of the time, well above guessing. A different method was best at naming the step, at 14.2%, not far above guessing (about 12%). Step results fell as logs got longer, to almost nothing on the longest. Stronger reasoning models did not solve it. Three experts needed about 84 hours in total to label the failures and were unsure about 15% to 30% of their labels. 028 builds on this benchmark, so the two are not independent.

**What changes.** Recording a trace is not the same as being able to diagnose from it. A trace helps most when it keeps what each step was given as well as what it produced, and long traces are hard for the reader to use. Whether a redacted trace keeps enough is open. The register's next test asks that question and nothing read here answers it.

**Why low.** No source read tests a privacy-minimal trace, compares a trace with the final result alone, or measures recovery.

## CI-007: authority bound to function

**Strongest support, 063.** A meta-analysis of 18 experiments on people working with automation. More automation went with better routine performance (rank correlation 0.51) and worse performance when people had to take over again (-0.34). In the six studies that crossed from analyzing information to choosing an action, both effects were stronger: 0.68 and -0.90. The stage that gets automated matters, and the trade-off looked strongest at that crossing.

**Its limits.** The correlations use ranks, so they show direction and consistency, not size. Some rest on a handful of studies, including the comparison at the crossing. Most participants were students, and only three studies used experts. It measures how people perform, not permissions. It supports one main boundary, not five.

**Strongest contrary, seen only through a reply.** Jamieson and Skraaning (2019) tested trained operators in a nuclear control room simulator. As the reply describes it, they found no loss in handling failures and better awareness with more automation, and argued that the model has little to offer designers of complex systems. Their paper was not read. The reply by Wickens et al. answers that the failure in that study was in the plant, not in the automation, that there were only eight crews per condition, and that the awareness measure was mixed up with something else. The reply is written by authors of 063, so it is not independent. It concedes that the evidence for scaling up to complex systems is still ambiguous.

**Closest evidence on agents, Noyan.** A test of agent permissions on a made-up company dataset. Limits based on a person's role removed 28% of the weighted permission exposure compared with granting everything. Adding a check of what each task needed removed 84%. The price was that a permission the task really needed was wrongly refused in 23% of tasks. Those wrong refusals also count toward the 84%. No setup met the author's own target. It is one independent researcher, 100 harmless test prompts, no live agent and no attack. Less exposure is not the same as less harm.

**What changes.** "One agent-wide level is not sufficient" is the better-supported half. Where to draw the lines is less settled: 063 points to the step from analysis to action, and Noyan drew lines by task and tool, not by the claim's five functions. Tighter boundaries also have a cost, which is needed work being refused.

**Why low.** No source read compares separate boundaries for the five functions with a single level, and the strongest evidence predates current agents.

## CI-008: evidence expires after change

**Strongest support, 040.** People played a decision game with an AI adviser that was updated halfway from 80% to 85% accurate. When the better model made errors in new places, the team scored lower than with no update. When its errors stayed where people expected them, the team improved. Separately, retraining simple models on more data often broke cases the old one got right.

**Its limits.** The game was abstract, with 25 paid online workers hired per condition and the lowest-scoring quarter then removed. The part read gives no significance tests for the update result. The "no update" line was projected, not measured. Only the model changed.

**More support, Yu et al.** The same prompts were run on successive versions of four commercial and open model families that judged search results. Newer was not reliably better. In one large drop, moving from GPT-4o Mini to GPT-5 Mini with one prompt cut exact agreement with human labels from 55.8% to 35.6%. With a different prompt, the same change improved it. Some small updates barely moved anything: one changed only 2.3% of judgments for the worse. It covers one kind of task, with no people in the loop.

**Strongest limiting source, Mohanty et al.** 252 people searched historical photos with either a 2017 or a much better 2021 face recognition model, switched at random without being told. They noticed a change about half the time, which is chance. Team recall rose a little (56% to 63%), and precision and false alarms did not change reliably. The authors conclude the better model brought no significant gain for the team. So a large model change neither hurt the team nor clearly helped it. People did behave differently: they finished sessions sooner, spent slightly longer on each comparison and were more willing to say yes.

**Its limits.** The models were shuffled between trials, so nobody built up reliance on the old one. It is one task, and the older model returned far more results (378 on average against 20). The study was not preregistered and did not correct for testing several outcomes, which weakens the recall gain. A second study with ten experienced users found conflicting beliefs about what had changed.

**What changes.** A material change does not always break earlier results, so "expires" is better read as "is unconfirmed until rechecked". The need to recheck still stands, because people could not notice the change themselves and the size of the effect depended on the update and even on the prompt. A small check after every update, growing when the results move, fits this evidence better than one fixed rule.

**Why low.** The claim covers changes to models, prompts, tools, policy, data, task and people's expertise. These sources test model changes only. None tests whether rechecking leads to better outcomes.

## Differences found between the ledger and the versions read

The ledger rows are left as they are. These are notes for a later correction, not silent edits.

- **028.** "Output-only" in the paper means each agent's outputs along the way, not the final result. The row should not be used to reject checking the final result, because that was not the comparison.
- **040.** The row speaks of AI-advised decision settings. The study with people used an abstract game. The real datasets were used only for the retraining part.
- **063.** The row's findings are rank correlations, some from few studies. They give direction, not size.

## Limits of this check

One agent did the reading and the write-up. A second agent of the same model family (Claude) took its own notes from the papers first, then checked this record. It found several factual errors and missing limits, corrected here, and argued that CI-004 did not meet the standard for `moderate`, so it was lowered. It read some papers only in part. Three of the five catalogued main sources could not be read to the end, as the table shows, so a limit stated only in their later sections could be missing here. One contrary paper is known only through a reply by the people it criticizes. The search for contrary evidence was targeted, not systematic, so a stronger contrary paper may exist. The validity words are judgments about these sources, not measurements. CI-003, CI-009 to CI-015 and CI-017 are still not fully appraised.
