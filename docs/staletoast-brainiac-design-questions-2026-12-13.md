# Brainiac design questions, 2026-12-13

**Status:** named design questions for scout passes, proposed by Jovan for the
Brainiac coordination system. They are not findings, sources or adopted guidance.
Each question names the existing claim (`CI-###`) or ranked research question
(RQ, from the [research ledger](collaborative-intelligence-research-ledger.md#ranked-research-questions))
it extends, or says that none covers it yet. Following the
[candidate intake](staletoast-candidate-intake.md) method, a scout pass may start
from any of these, and any source it finds is promoted through the existing
ledger, appraisals and claim register at its stated depth.

**Why now:** Brainiac's rubric v1 scored its own system and mapped each rubric
area and each of its twelve models to this repository's claim register (register
at commit e7d3882). Five rubric areas and one model (Learning) have thin or no
backing. Brainiac's rule ledger now cites these claims by ID, so new findings
here can change Brainiac's rules. No private data is in this file.

## A. Research gaps found by the rubric check

| ID | Design question | Extends | Gap state |
|---|---|---|---|
| BQ-01 | Does work continue correctly when a different model family picks it up from a shared record? | CI-010, RQ 4 | thin |
| BQ-02 | What, and how much, must an agent read first before it starts, beyond the choice of retrieval method? | CI-014, RQ 14 | thin |
| BQ-03 | Does turning a correction repeated three times into a rule improve outcomes, and when does it make them worse? | none | uncovered |
| BQ-04 | When does starting on a smaller model and escalating beat starting on the largest, counting cost and rework? | CI-004, CI-005, RQ 1 | thin |
| BQ-05 | Which attacks are specific to agent teams sharing records: injection through a shared record, credential exposure, agents exceeding their asked scope? | CI-007, RQ 3 | thin |
| BQ-06 | How do teams detect a stalled or failed agent and recover its work without loss? | CI-006, CI-011 | thin |
| BQ-07 | What do interruptions and decision load cost the person directing agents, and what keeps their trust calibrated? | CI-003, RQ 11 | thin |
| BQ-08 | What makes a published workflow reusable by others, and does one shared voice source reduce rework? | CI-012 | thin |
| BQ-09 | Which of CI-002, CI-007, CI-013 and CI-017 hold up under full appraisal rather than the current screen? | CI-002, CI-007, CI-013, CI-017 | appraisal depth |

## B. Layers added in Brainiac rubric v2

| ID | Design question | Extends | Gap state |
|---|---|---|---|
| BQ-10 | Human authority and direction: who can approve, stop and redirect, and is the current mode visible to them? | CI-011, RQ 11 | partial |
| BQ-11 | Security: what controls keep an agent team's tool authority safe against adversarial content? | RQ 3 | thin |
| BQ-12 | Reliability and recovery: which signals show that work survives an agent failure? | CI-006 | thin |
| BQ-13 | Human experience: how should a system serving one person measure its burden on that person, not just task success? | CI-003, CI-012 | thin |
| BQ-14 | Collaborative intelligence: on a person's real kinds of work, when does the human and agent team beat its best member and the workflow it replaced? | CI-001, CI-015, RQ 1 | contested |
| BQ-15 | Autonomy: how should unattended authority be earned per function, expire after change, and be revoked after failure? | CI-007, CI-008, CI-013 | partial |

## C. One standing question per Brainiac model

| ID | Model | Standing question | Extends |
|---|---|---|---|
| BQ-16 | Decision | When is a piece of collaborative work worth doing, and how should it be scored before it starts? | CI-001, CI-004 |
| BQ-17 | Memory | What should a shared record keep, update and expire so the next agent continues correctly? | CI-009, CI-006, CI-008 |
| BQ-18 | Risk | How should authority and data access scale with consequence, including attacks on agents? | CI-007, CI-010 |
| BQ-19 | Judgment | When should an agent act alone, defer to a person, or route to another agent? | CI-007, CI-013, CI-003, CI-011 |
| BQ-20 | Context | What and how much must an agent read first so its effort goes to the work? | CI-014, CI-010 |
| BQ-21 | Verification | What makes a claim of done trustworthy enough to build on? | CI-017, CI-008, CI-002 |
| BQ-22 | Feedback | How should results be graded so the grade changes what happens next? | CI-002, CI-001, CI-015 |
| BQ-23 | Learning | Does turning a repeated correction into a rule improve outcomes? | none |
| BQ-24 | Voice | How should agents speak to and as the person they serve, and does one voice source cut rework? | CI-012 |
| BQ-25 | Workflow | How should work move from request to done across builders, reviewers and gates? | CI-016, CI-002, CI-006 |
| BQ-26 | Coordination | How should work be split across agents and model families so no one hoards it and handoffs hold? | CI-016, CI-005, CI-013 |
| BQ-27 | Cost | When does starting small and escalating beat starting large, counting cost and rework? | CI-004, CI-001, CI-005 |

## D. One adversarial question per Brainiac model

Each asks for the strongest critiques, failure cases and attacks on the model's
approach. Counter-evidence is rated beside the supporting research, so a concept
that keeps losing to its critics drops in rating. Today four cited claims record
contrary or limiting evidence (CI-001, CI-005, CI-012, CI-016), and every claim
has a null case; these questions ask for more.

| ID | Model | Adversarial question | Extends |
|---|---|---|---|
| BQ-28 | Decision | When does scoring work before it starts pick the wrong work, or cost more than it saves? | CI-001 contrary evidence |
| BQ-29 | Memory | How do shared records go wrong: stale facts trusted, poisoned entries, or records nobody reads? | CI-008, CI-009 null cases |
| BQ-30 | Risk | Which attacks or edge cases slip past consequence tiers and data-boundary checks? | CI-007, CI-010 null cases |
| BQ-31 | Judgment | When does routing decisions to a person make outcomes worse, through fatigue, rubber-stamping or delay? | CI-003, CI-013 |
| BQ-32 | Context | When does a front-door summary mislead an agent more than reading the source would? | CI-014 null case |
| BQ-33 | Verification | When does cross-family review miss what same-family review catches, or agree on the same mistake? | CI-017 null case |
| BQ-34 | Feedback | When do process grades reward following the steps over a good outcome? | CI-002, CI-001 contrary evidence |
| BQ-35 | Learning | When do rules made from repeated corrections harden a mistake or block a better approach? | none |
| BQ-36 | Voice | When does a strict voice standard cut clarity or trust for some readers? | CI-012 contrary evidence |
| BQ-37 | Workflow | When do fixed plays and gates slow urgent or unusual work more than they protect it? | CI-016 contrary evidence |
| BQ-38 | Coordination | When does splitting work across agents and families lose context or create conflicts the split was meant to prevent? | CI-016, CI-005 contrary evidence |
| BQ-39 | Cost | When does starting on a smaller model cost more in rework, delay and review than starting large? | CI-004, CI-001 contrary evidence |

BQ-03 and BQ-23 ask the same thing from two directions and should share one scout
pass. BQ-04 and BQ-27 likewise.

## How these are used

- A scout pass names one BQ ID as its design question and logs its search as
  the candidate intake method requires.
- A source found this way enters the ledger at its screened depth. A BQ entry
  never changes the claim register by itself.
- Brainiac reads the claim register by ID. When a claim's text or disposition
  changes, Brainiac's rule ledger check is rerun against the new register.
- A BQ entry is retired, not deleted, when a claim covers it; record the claim ID
  and date here.
