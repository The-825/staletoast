# Claim source check: the last nine claims

December 25, 2026. This is the third batch, after [CI-001, CI-002 and CI-016](staletoast-claim-source-check-2026-12-24.md) and [CI-004 to CI-008](staletoast-claim-source-check-2026-12-25.md). It reads the strongest supporting and strongest contrary sources found for CI-003, CI-009 to CI-015 and CI-017 in the [claim register](collaborative-intelligence-claim-register.md) and says what holds. All 17 claims have now had this check. It gives no scores, adds no catalog source, and changes no chart or export.

## Result

| Claim | Does it hold? | What limits it | Validity |
| --- | --- | --- | --- |
| CI-003, reliance is a behavior | Yes: what people report is not a substitute | Reported trust can still be a useful warning sign, when it is asked often and people learn how each case turned out | low |
| CI-009, memory is more than recall | Yes for updates, not answering, time and deletion | Five of the parts it names are not tested in these sources, and two barely are | low |
| CI-010, share enough, not everything | Partly. Sharing the rules matters, and a compact record can beat a recent transcript of the same size | The full history still scored higher, and handoff format did not matter reliably | low |
| CI-011, review needs visible state and recovery | Having authority was not enough to catch hidden mistakes | Showing the state did not clearly fix that either, and nothing read tests recovery | low |
| CI-012, judge an explanation by a named behavior | Yes. The same design looked good on one measure and bad on another | Some explanations do help, when they make a mistake easy to spot | low |
| CI-013, routing evidence is calibrated and expires | Calibration has support | A routing rule can adapt to new experts from a few examples, so "expires" need not mean "start over" | low |
| CI-014, match retrieval to the query | Different methods do win on different questions | One combined method beat keyword search on 16 of 18 test sets. Links to versioned sources are not tested | low |
| CI-015, average quality can hide lost variety | Yes for one short task | One larger study found the opposite, and repeated use is not tested | low |
| CI-017, self-review is not independent checking | Yes for the 2023 models tested, on reasoning tasks | Training with an outside answer checker helps, and a different vendor's model is not fully independent either | low |

Validity answers the method's question: how credible is the reviewed design for this exact claim? The standard is the one used in the first two batches: a claim is marked `low` when the sources read support its direction but none tests its exact wording. It covers only the sources read. The other sources linked to each claim remain `screened`.

## What was read

Everything was read on December 25, 2026 (UTC), from the PDF of the arXiv version named. "Main text" means the abstract through the conclusion, including methods, results and stated limits.

| Source | Version | Read for | Read | Not read |
| --- | --- | --- | --- | --- |
| 009, Buçinca et al. | arXiv 2102.09692v1 | CI-003, CI-012 | Main text | Appendices |
| 043, Wu et al. (LongMemEval) | arXiv 2410.10813v2 | CI-009 | Main text | Appendices |
| 083, Verma and Nalisnick | arXiv 2202.03673v2 | CI-013 | Main text | Appendices |
| 086, Doshi and Hauser | arXiv 2312.00506v3 | CI-015 | Abstract through discussion, start of the methods | Rest of the methods, supplement |
| C-442, Vasconcelos et al. | arXiv 2212.06823v2 | CI-003, CI-012 | Main text | Appendices |
| C-479, Chen et al. | arXiv 2612.04274v1 | CI-010 | Main text | Appendices |
| Spillner et al., [trust and overreliance](https://arxiv.org/abs/2603.05229v1) | arXiv 2603.05229v1 | CI-003 | Main text | Appendices |
| Srinivasan and Thomason, [adjusting to reported trust](https://arxiv.org/abs/2502.13321v2) | arXiv 2502.13321v2 | CI-003 | Main text | Appendices |
| [STALE](https://arxiv.org/abs/2605.06527v1) | arXiv 2605.06527v1 | CI-009 | Main text | Appendices |
| [MemCut](https://arxiv.org/abs/2610.21405v1) | arXiv 2610.21405v1 | CI-009 | Main text | Appendices |
| Wang et al., [Facts Without Rules](https://arxiv.org/abs/2608.29028v1) | arXiv 2608.29028v1 | CI-010 | Main text | Appendices |
| Li et al., [HSC-Bench](https://arxiv.org/abs/2610.36523v1) | arXiv 2610.36523v1 | CI-010 | Main text | Appendices |
| [Looks Fine to Me](https://arxiv.org/abs/2610.27801v1) | arXiv 2610.27801v1 | CI-003, CI-011 | Main text | Appendices |
| Grunde-McLaughlin et al., [overseeing agents](https://arxiv.org/abs/2602.16844v1) | arXiv 2602.16844v1 | CI-011 | Main text | Supplement |
| Tailor et al., [Learning to Defer to a Population](https://arxiv.org/abs/2403.02683v2) | arXiv 2403.02683v2 | CI-013 | Main text | Appendices |
| Han et al., [RAG vs. GraphRAG](https://arxiv.org/abs/2502.11371v4) | arXiv 2502.11371v4 | CI-014 | Main text | Appendices |
| Thakur et al., [BEIR](https://arxiv.org/abs/2104.08663v4) | arXiv 2104.08663v4 | CI-014 | Main text | Appendices |
| Ashkinaze et al., [AI ideas and collective diversity](https://arxiv.org/abs/2401.13481v3) | arXiv 2401.13481v3 | CI-015 | Main text | Appendices |
| Huang et al., [models cannot self-correct reasoning yet](https://arxiv.org/abs/2310.01798v2) | arXiv 2310.01798v2 | CI-017 | Main text | Appendices |
| Kumar et al., [SCoRe](https://arxiv.org/abs/2409.12917v2) | arXiv 2409.12917v2 | CI-017 | Main text | Appendices |
| Kim et al., [correlated errors in language models](https://arxiv.org/abs/2506.07962v1) | arXiv 2506.07962v1 | CI-017 | Main text | Appendices |

The first four are in the research ledger. C-442 and C-479 are candidates there. The rest are leads cited here, not catalogued sources. No data was reanalyzed and no code was run.

## CI-003: reliance is a behavior

**Strongest support, Spillner et al.** 298 people judged 15 made-up student cases with a simulated AI that was right 73% of the time. How much they said they trusted it was only weakly tied to how often they went along with it (correlation 0.25, 95% CI 0.14 to 0.35). People who said they knew the subject reported more trust, but did not rely on it more. Explanations did not change overreliance. Asking people to decide first raised it.

**More support, 009 and Looks Fine to Me.** In 009, 199 people chose ingredient swaps for a pictured meal with help from a simulated AI, and trust and preference went with worse results when the AI was wrong. In Looks Fine to Me, 36 people reviewed code written by an agent. They left 43 of 71 hidden defects unfixed, and in 34 of those 43 they rated their confidence 4 or 5 out of 5.

**Strongest contrary, Srinivasan and Thomason.** People rated their trust after every one of 30 problems and saw right away whether the AI had been correct. That rating tracked what they did next closely (0.80 to 0.95). Using it to decide when to show a supporting or an opposing explanation cut wrong reliance by 9% to 38% in the moments when trust was very low or very high. Showing explanations all the time helped less and sometimes hurt.

**Its limits.** Those correlations come from averages at each trust level across people, using only cases where person and AI disagreed, so they cannot be compared with Spillner's figure for individual people. Groups were 20 to 30 people, and the AI was simulated in all but one study. The authors note that instant feedback is rare in practice. High trust also went with worse reliance: doctors accepted 26% of the AI's wrong diagnoses when trust was high, against 8% when it was not.

**Also contrary, C-442.** In its last study, people gave up more pay to get the explanations that had cut overreliance in the earlier studies. That is a choice, not something people said about themselves, so it is weak evidence against this claim.

**What changes.** Stated trust can be a signal of when to step in. It is not proof that the reliance was right. The claim says "not substitutes", and that stands.

**Why low.** None of these studies changes how good the AI is partway through, and none covers adoption, trust, confidence, explanations and preference together.

## CI-009: memory is more than recall

**Strongest support, STALE.** 400 scenarios where a stored fact had gone out of date. The best model was right 55% of the time overall. On one type of change it noticed the fact was stale 92% of the time, but pushed back on a question built on the old fact only 30% of the time. One memory system had found the new fact in 78% of the cases checked and still often answered wrong. Finding the right memory and using it are different abilities.

**More support, MemCut.** Researchers deleted the message in which a secret was first shared. The memory systems then looked much more forgetful: their own recall fell by 12 to 50 points. But when a reader was handed marked traces left in other messages, it could still work out the secret 85% to 99% of the time. After a model picked ten more messages to delete, it still could 39% to 76% of the time. Failing to recall something does not mean it was deleted.

**Limits of both.** The conversations are written by models and the secrets are invented. The deletion methods in MemCut are test setups, not any product's delete feature, and its reader got more help than a real snooper would. STALE also reports its authors' own fix on their own benchmark.

**The strongest contrary reading, 043.** This benchmark treats extraction, combining sessions, updates, time and declining to answer as separate abilities, which supports the claim. But it also found that better retrieval carried through to better answers: one change raised recall by 9.4% and accuracy by 5.4%. But not always: storing only extracted facts raised recall in one setup while accuracy fell. It had no deletion test, and only 30 of its 500 questions check whether a system declines to answer.

**What changes.** Nothing in the direction. Deletion now has direct evidence: test what is left behind, not whether the system still answers.

**Why low.** The claim lists 13 parts. These sources test about six. Role, capacity, provenance, custody and isolation are not tested, and causal reasoning and efficiency are barely touched.

## CI-010: share enough, not everything

**Strongest support, Facts Without Rules.** One model summarized information for another under a 25-word limit. Nearly all the facts survived (97% or more). The rules about who may see them survived 53% to 69% of the time, across four models. When the rule was passed on as a vague "use discretion", the next model leaked the exact information in 18 to 35 of 48 cases. When it was passed on as a clear instruction, it leaked in 1 to 3. A model judge that also counted paraphrases found more of both: 31 to 44, and 1 to 8.

**Its limits.** 36 made-up scenarios. A single model holding the full rule, with no handoff, also leaked in 11 to 20 of 48 cases, so the handoff is not the only cause. The setup that leaked least used a correct list of who may see what, written by hand. With 5% of the list wrong, leaks were 2 to 3 of 48. With the list turned upside down, they were 35 to 44.

**Support and a limit, HSC-Bench.** Agents picked up unfinished work from either a structured record (facts, commitments, finished steps, what is left) or the most recent transcript of the same length. The record did better on code tasks for all six models, and on meeting every requirement for all six, though one model's average score went down. But on the tasks where it was tested, the full history scored higher than the record for all six, by about 2 to 9 points. Under one stricter check of order status, the advantage over the transcript turned negative for five of six models, though for only one was that clearly more than chance. The comparison also favors the record: it was built by a strong model from the whole history, while the transcript showed only recent turns.

**Strongest contrary, C-479.** Seven rounds of tests planned in advance, over 8,000 runs and nine models. No difference between ways of handing work over held up across the task sets. One agent reading the whole request was the cheapest option everywhere, though not always the most accurate: it scored about 15 points below the best split design on one new task set.

**Its limits.** It tests splitting work and merging it, not one agent taking over from another. The tasks are small and made up, from six designs by the same authors. The strongest models did so well that differences had little room to show. The plans were locked with a file fingerprint, not filed with a public registry. Workers given only a brief sometimes did better than those given everything, which fits this claim, but not consistently.

**What changes.** The part about constraints is the best supported: a handoff should carry the rules as clear instructions that say who may see what, not only the facts. Our reading, not a tested result, is that a packet earns its place when the full history is too long, too costly or too private to share. It should not be sold as better than the full history, and its format should not be credited with a gain until that is tested on the task.

**Why low.** Shared ownership and shared correction state are not tested. On whether agents can do without the full content, the evidence is unsettled rather than supportive. The register's consistency word moves from `convergent` to `mixed` for that reason.

## CI-011: review needs visible state and recovery

**Strongest support, Looks Fine to Me.** The 36 reviewers could edit, test and reject the agent's code. When the defect did not show up in the checks they were given, they resolved 28 of 71. Nearly all did extra checking (65 of 71), about half turned up evidence of the problem (35), and 30 recognized it. Having the authority and using it were not enough.

**Its limits.** The defects were planted and the tasks were short. Detection ran from 8% to 75% depending on the task. What was hidden was a defect, not the system's mode or routing. Fixes rose from 28% in the first round to 51% in the second, which may be learning or task order. Nobody was tested on taking over after a long stretch of routine work. How thorough people felt they had been did track whether they caught the defect, so self-report was not useless.

**Strongest limiting source, Grunde-McLaughlin et al.** In a small first study, 12 people each worked with an agent whose full trace they could see and that they could take over from at any time. Many of the answers were still wrong, 10 of 12 on the hardest task. The authors then built a view that showed the agent's requirements and assumptions, with links to the trace. In a test with 12 people, accuracy barely moved (73% to 77%). They found errors faster, though that could be chance. When people accepted a wrong answer, they were more confident in it with the new view than without.

**Its limits.** 12 people is very small and most of the differences could be chance. All were employees of a large technology company, the authors work for the company that makes the agent, and the added notes were written by hand. In the last test people judged finished runs and could not take over. They could see a trace in every version, so it does not test hidden state.

**What changes.** The claim says hidden state makes authority hollow. It does not say that showing the state makes authority real, and it should not be read that way. The register now says so.

**Why low.** No source read hides mode, routing or system state and compares that with showing it. None tests recovery after routine automation.

## CI-012: judge an explanation by a named behavior

**Strongest support, 009.** People given AI suggestions with plain explanations did better overall than people with no AI (0.35 against 0.17). But when the AI was wrong they did worst: 0.03 of decisions were fully right, against 0.18 with no AI. Designs that made people think first cut reliance on one part of the task (0.48 against 0.64 of wrong suggestions accepted), but not reliably on the overall decision (0.26 against 0.30). When the AI was wrong, people who liked or trusted a design more did worse. Asking only whether people got better results on average, or liked the design, would have missed that.

**Its limits.** One low-stakes task about food, with online workers and a simulated AI. No reported group got suggestions without explanations, so the study cannot say what the explanation itself added. The think-first designs did not beat plain explanations overall, and when the AI was wrong they still trailed having no AI (0.09 against 0.18).

**Strongest contrary, C-442.** Across five studies with 731 people solving mazes, explanations that made a mistake easy to spot did cut overreliance on hard mazes, and a later study with new participants found the same. They made no reliable difference on easy or medium mazes in the first study. Written explanations did not help. Paying people more for being right also cut overreliance.

**Its limits.** The explanations pointed straight at the answer, which real systems seldom can. The mazes were low stakes and nobody used the tool for long.

**What changes.** "Explanations do not help" would be wrong. They help when they make checking cheaper than doing the work. That is a reason to name the behavior first, which is what the claim asks for. C-442 itself measures one named behavior.

**Why low.** This claim is a rule about how to evaluate, and these two studies are good examples of why. Neither tests correction or escalation, and neither compares judging by a named behavior with judging by confidence.

## CI-013: routing evidence is calibrated and expires

**Strongest support, 083.** A common way to train a system to decide "handle it or pass it to an expert" gave broken confidence figures. For 39% of the images in one test set, it put the expert's chance of being right above 100%. A different training method fixed most of this (average error 3.0% against 7.6%) with similar or better accuracy.

**Its limits.** The experts were simulated and the tasks were sorting images and text. It shares authors with the limiting source below, so the two are not independent. It covers one fixed expert, not a change of expert or task.

**Strongest limiting source, Tailor et al.** The authors agree that a rule trained for one expert can fail when the expert changes. But their rule learns from many experts, then adapts to a new one from a small set of examples (50 for two of the image sets and 140 for the medical one). So if a rule was trained on many similar experts, a change of expert can need only a small sample, not a rebuild.

**Its limits.** The new experts were simulated and came from the same kind of pool as the training ones. The benefit shrank when experts were alike. With no examples to go on, the system almost never passed work on. The authors leave experts who change over time to later work.

**What changes.** "Expiring" is better read as "needs a fresh look at the current expert's work", which can be small when the rule was trained on many similar experts. That matches what the second batch found for CI-008.

**Why low.** No source read tests real people as the experts, a change in the kind of work coming in, option coverage, or keeping a way to escalate.

## CI-014: match retrieval to the query

**Strongest support, Han et al.** One setup compared plain retrieval with several graph and summary methods. Plain retrieval did best on simple fact questions (64.8 against 63.0 for one graph method). That graph method did better on questions about time (50.6 against 30.7). On the mixed set, 11.6% of questions were answered only by plain retrieval and 13.6% only by the graph method. Searching only high-level summaries lost details and mostly failed to say "not enough information" when that was the right answer (19% against 96%), though it did best of all on comparison and time questions.

**On leaf evidence.** Keeping the source text next to graph facts raised the result from 41 to 49, and the best graph method still returned original passages. On two other test sets, about a third of the answers were missing from the extracted graph altogether. That supports keeping a path back to the source text. Nothing here tests versions of a source, or links a person can follow.

**Its limits.** Overall scores for the better methods were close, 67 to 70. "Plain retrieval" here is meaning-based search, with no keyword search to compare. On the one set where cost was measured, building a graph took about 40 to 57 times as long as a plain index, though one graph method was then faster to search. The questions come from public test sets, and the authors include staff of large technology companies.

**Strongest contrary, BEIR.** Across 18 test sets and ten systems, one combination, keyword search followed by a second model that reorders the results, beat keyword search alone on 16. All four meaning-based (dense) systems did worse than keyword search on average. So a good default covers a lot of ground.

**Its limits.** The authors also conclude that no single approach was best on every set, which supports the claim. On the data the newer systems were trained for, keyword search trailed them by 7 to 18 points. No graph, hierarchical or long-context method was tested. The systems are from 2021. That combination was the slowest tested. The scoring also favored keyword search, because many good results from other methods had never been judged. When the missing ones were judged for one set, a dense system went from level with keyword search to clearly ahead.

**What changes.** Start with one strong combined method and add another only for the kinds of question where it is shown to fail. Han et al. also found that using both methods together generally beat choosing between them for question answering, at a higher cost.

**Why low.** The second half of the claim, links to versioned leaf evidence, is not tested in either source. Neither compares all six approaches.

## CI-015: average quality can hide lost variety

**Strongest support, 086.** 293 people each wrote an eight-sentence story, some with story ideas from GPT-4. 600 others rated them. Stories with AI ideas were rated more novel (by 6.7%) and more useful (by 6.4%), mostly thanks to the less creative writers. They were also more like each other, by a small amount: under one point on a 100-point scale. The study was preregistered.

**Its limits.** One short task, done once, with one model and one prompt. Similarity was measured by software. The study does not test repeated use. The authors only suggest what could happen over time.

**Strongest contrary, Ashkinaze et al.** 844 people from 48 countries came up with unusual uses for everyday objects, in chains where each person saw earlier ideas. When four of the six examples shown came from ChatGPT, the ideas of the group became more varied, not less. Individual creativity did not change.

**Its limits.** Software scored the creativity, not people. With only two AI examples of the six, variety rose slightly and only when the source was not shown. People only looked at AI ideas as examples. They did not ask for help or work with the AI. One task, five objects, volunteers and an older model.

**What changes.** The two studies point in opposite directions, and how the AI was used differs: ideas made for your own story in one, mixed examples in the other. The claim says "can", and 086 shows that it can. It should not be read as "AI help reduces variety". Consistency moves from `sparse` to `contested`.

**Why low.** Repeated assistance and resilience are both in the claim, and neither is tested.

## CI-017: self-review is not independent checking

**Strongest support, Huang et al.** Models were asked to review and fix their own answers with no outside help. After two rounds, accuracy was lower in every case shown: GPT-4 went from 95.5% to 89.0% on grade-school math after two rounds. When the test told the model which answers were already right, scores rose instead, so earlier reports of success depended on outside information. Copies of one model debating (83.2%) beat a single answer, but did no better than the same number of answers put to a vote (85.3%).

**Its limits.** Models from 2023, reasoning tasks only. The authors say self-review may still help with style, preference or safety.

**Strongest contrary, SCoRe.** A model trained for it did learn to fix its own math answers: 60.0% to 64.4% on the second try, where the untrained model got worse. Code improved as well, and by more than the untrained model's own small gain.

**Its limits.** The training used an outside answer checker or tests, so the skill was built from independent checks. It allows one round, on math and code only. It is the maker's own study.

**A boundary, Kim et al.** Across hundreds of models, when two were both wrong they gave the same wrong answer 42% of the time on one large set, where chance would give 13%. On another it was 60%, where chance would give 33%. Sharing a maker or a design raised this, and so did being more accurate. Models acting as judges overrated weaker models, most of all ones from their own maker.

**What changes.** The claim limits "the same model family". These results suggest a second family is a better check, but not a fully independent one. That is an inference: the study measured shared mistakes on multiple-choice questions and resume ratings, not reviews. Independent checking means a test, a tool, the source or a person. That applies to this record too: its second readers are the same model family as its first.

**Why low.** None of these tests a durable claim, a correction to a record or a change in authority.

## Differences found between the ledger and the versions read

The ledger rows are left as they are. These are notes for a later correction, not silent edits.

- **009.** The row says the think-first designs reduced overreliance more than plain explanations. That was reliable for one part of the task (spotting the main carbohydrate), not for the overall decision. The row also says the strongest designs got the least favorable ratings, but the differences in trust and preference between the two kinds of design were not reliable.

## Limits of this check

One agent did the reading and the write-up. Two more agents of the same model family (Claude) split the claims, took their own notes from the papers first, then checked this record. They found no wrong figure from a table for five of the claims, and for the other four one range that left out a model and one set of counts tied to the wrong scoring method. They also found results credited to the wrong cause, claims worded too strongly and missing limits. Those are corrected here. The search for contrary evidence was targeted, not systematic, so a stronger contrary paper may exist. Many of the newer papers are preprints that have not been through peer review, and several report their authors' own system or benchmark. Appendices were not read, so a limit stated only there could be missing. The validity words are judgments about these sources, not measurements. `low` on all 17 claims but one does not mean the claims are wrong. It means the evidence read supports their direction and not their full wording.
