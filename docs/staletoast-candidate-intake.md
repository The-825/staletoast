# StaleToast candidate intake

**Status:** public research queue and pattern-only method. It does not implement a
scout, establish research validity, or change shipped guidance. This pass assumes
public paper pages and public repositories. Verified source identity is not
verified performance.

## Use the existing records

A candidate can disappear between discovery and appraisal, or be counted twice
under a new title. Keep this queue as a short routing view, then promote into the
existing [source ledger](collaborative-intelligence-research-ledger.md), [source
appraisals](collaborative-intelligence-source-appraisals.md), [claim
register](collaborative-intelligence-claim-register.md), or [repository
landscape](collaborative-intelligence-repository-landscape.md). Do not maintain a
second findings ledger.

1. Start each scout pass with a named `CI-###` claim or design question. Search
   public GitHub, public Reddit discussions, scholarly sites, and the general
   web as discovery channels. Log the date, sources searched, exact query,
   date window, inclusion and exclusion rules, and inaccessible material under
   the collection rules in [Method v2.0](collaborative-intelligence-method-v2.md).
   A scout hit is a lead. A Reddit discussion is not evidence for a paper's
   result or a repository's mechanism; follow it to a primary source.
2. Open the primary paper page or canonical public repository. Record its stable
   arXiv, DOI, or repository URL; source version or 40-character commit; source
   date; verification date; and public evidence pointer. Check title, authors,
   aliases, fork or product lineage, and existing ledger IDs before assigning a
   queue ID. Use `Q-P-###` for papers and `Q-R-###` for repositories. Keep the ID
   after disposition; link duplicates to the surviving ID.
3. State the exact claim fit and what was actually read. Use Method v2.0 paper
   depth or the [repository method](collaborative-intelligence-repository-landscape-method.md)
   depth. Record both supportive and contrary signals, uncertainty, possible
   shared evidence family, and the next check. A repository README claim is a
   mechanism observation at most, not an outcome test.
4. Rank appraisal work by claim relevance, potential to change an existing
   conclusion, directness, evidence gap, and independent evidence family. Mark
   each dimension high, medium, low, or unknown with a short reason. Order by
   the strongest case for reducing a consequential uncertainty, not by source
   count, stars, recency, or a composite score. Ties remain ties.
5. Set one intake state: `verify`, `appraise`, `watch`, `duplicate`, `exclude`,
   or `promoted`. Give the next check or exclusion reason. `Promoted` means
   linked records were updated at their defensible depth; it never means a
   finding was adopted. Compare any proposed public guidance change against
   the exact evidence and route wording through separate review.
6. Reassess the queue and linked records when the paper is revised, corrected,
   or published; a repository's pinned revision, license, or lifecycle changes;
   contrary evidence arrives; or Method v2.0's task, model, policy, population,
   outcome, or implementation triggers apply. Record the old and new rank,
   reason, date, and affected IDs. Do not silently overwrite an appraisal.

For a paper promotion, add its identity and bounded finding to the source ledger,
its depth and risk flags to source appraisals, then update the claim register
only if claim-specific evidence warrants it. For a repository, first reconcile
identity and lineage against the cumulative public landscape and its collection
log. Portable identity intake may expand; a detailed appraisal requires a named
mechanism gap, pinned snapshot, and the repository method's evidence procedure.
The detailed-appraisal saturation rule does not cap portable intake.

## Brainiac design questions, 2026-12-13

[Thirty-nine named design questions](staletoast-brainiac-design-questions-2026-12-13.md) (BQ-01 to BQ-39) from Brainiac's rubric check: research gaps, new rubric layers, one standing question per Brainiac model and one adversarial question per model. Each names the claim or ranked research question it extends. A scout pass may start from any of them; none is a finding.

## Rolling chart and cumulative archive

The StaleToast view uses two dated editorial charts: one for
collaborative-intelligence papers and one for public repositories that work
with agentic methods, models, or concepts. The existing ledgers retain the
cumulative archive behind both.
The charts are not scientific confidence rankings, adoption lists, or a
permanent top-100 limit. Link entries across charts through a shared `CI-###`
claim or named design question, while using paper validity and repository
mechanism evidence separately. Show each entry's as-of date, current and prior
rank, movement, rank reasons, evidence state, and history link. A drop from a
chart does not delete an archived source or reverse a prior appraisal. Re-rank
only on a logged new source, claim need, contradiction, correction, or material
change, and preserve the previous rank and date.
Chart publication and dated history ship through
[weekly Hot100 preparation](weekly-hot100.md) and
[how the Hot 100 judges](hot100-method.md). Source-link errata live in
`staletoast-chart-link-corrections.json`.

## Reviewed downstream handoff

A ranked candidate may suggest a source-linked proposal for an owning
repository's memory or development backlog. Name the target, bounded
claim or problem, evidence state, next test, and owner. Review the proposal in
that repository before changing its records or plan. Do not copy a source
summary into memory as a confirmed fact or treat chart rank as adoption
authority. Keep private target context in its owning repository; this public
queue contains only public sources and public-safe aggregate relevance.

## First source-checked pass

**Question:** Which public studies could test memory authority or repeated
human-agent adaptation under `CI-009` and related governance claims?
**Scout:** gap-directed review of two supplied arXiv leads on 2026-10-08.
**Query:** exact identifiers `2609.01836` and `2609.04141` at arxiv.org.
**Screen:** two primary abstract pages opened; both included as distinct
preprints, with no matching arXiv ID or title in the existing public docs.
Full-text methods, independent replication, and repository code were not
reviewed. No repository candidate was verified in this pass.

| Queue ID and primary record | Claim fit and screened signal | Rank and reason | State and next check |
|---|---|---|---|
| Q-P-001: [Cerruti, Okamoto, and Erol, arXiv:2609.01836v1](https://arxiv.org/abs/2609.01836), submitted 2026-09-01; verified 2026-10-08 | `CI-009` memory and authority boundary. The authors report a benchmark in which incorrect stored permissions led to unauthorized actions and describe safeguards with a legitimate-action tradeoff. This is an abstract-level account of the authors' tests, not independent validation or a general rate for deployed agents. | High relevance, high potential to qualify memory authority, medium directness, high appraisal gap, unknown independence. First for full-text appraisal. | `appraise`: inspect task construction, authorization ground truth, baselines, false rejection, and transfer before touching the claim register. |
| Q-P-002: [Wang et al., arXiv:2609.04141v1](https://arxiv.org/abs/2609.04141), submitted 2026-09-03; verified 2026-10-08 | `CI-009` repeated interaction and `CI-004` human effort. The authors report adapting agents to individual writing and visual tasks and an evolving evaluation rubric. The abstract does not establish net benefit after collection, review, and adaptation costs, or authorize persistent personal data collection. | Medium relevance, medium potential to qualify the claims, medium directness, high appraisal gap, unknown independence. Second for full-text appraisal. | `appraise`: inspect comparators, task split, participant selection, cost, retention, and failure measures before touching the claim register. |

Both records are `screened` only at the abstract level. They are distinct from
the existing paper records by arXiv ID and title. Their findings are reported
claims, not adopted findings. A later pass must record its own search and
screening counts rather than treating this bounded lead check as exhaustive.

## Daily source ingestion, 2026-10-11

The [dated search record](staletoast-scout-2026-10-11.md) promotes Q-P-003 and
Q-P-004 into screened candidate records C-011 and C-012, and Q-R-001 and
Q-R-002 into README-screened repository records R-313 and R-314. This is
ledger ingestion at stated depth, not full-text promotion or adoption. Current
editorial priority is local to the named scouting question; no global chart
rank or historical chart movement is asserted.

## Daily intake, 2026-10-12

C-013 and C-014 are primary-abstract screened candidates; R-315 is README screened. Local appraisal order: STAR first for typed inter-agent recovery, Farag second for staged embodied recovery. Global ranks remain unchanged. All are backlog, not adoption. See the [dated scout record](staletoast-scout-2026-10-12.md).

## Requested expansion, 2026-10-12

The requested expansion added C-015 through C-024 and R-316 through R-335 at their recorded review depth. All remaining discovery leads are retained in the next-round pool, including reason and next verification step. See [the expansion receipt](staletoast-expansion-2026-10-12.md) and [all-source appraisal priorities](staletoast-appraisal-priorities.md).

## Daily intake, 2026-10-13

Q-NEXT-018 now links to C-025 at primary-abstract depth; Hatchet is added as
README-screened R-336. The pool retains unselected sources and prior dispositions.
See [the dated receipt](staletoast-scout-2026-10-13.md). Neither ingestion changes
the claim register or grants adoption authority.

| Queue ID | Primary source and linked record | Disposition and next check |
|---|---|---|
| Q-P-005 | [Serving a Revisable World v1](https://arxiv.org/abs/2610.01160v1), C-025, retained lead Q-NEXT-018 | promoted into candidate intake at abstract depth; full methods remain to appraise |
| Q-R-003 | [Hatchet pinned README](https://github.com/hatchet-dev/hatchet/blob/4a02006a40cff43180ca2f56c59113a1b12eca76/README.md), R-336 | promoted as a README screen; test current cancellation and recovery before any use |

## Project-aware scout feedback, 2026-11-22

**State:** experiment feedback awaiting appraisal. The design question is whether a named repository problem and inspected baseline make a broad source screen more useful for choosing a pilot.

The [Claude Code skills documentation](https://code.claude.com/docs/en/skills#inject-dynamic-context) describes supplying current project context when a skill runs. The [pinned Breadcrumbs worksheet](https://github.com/The-825/breadcrumbs/blob/f07fbd51cbe22321005bdcbd05e48582281bf7ec/templates/workflow-worksheets/source-to-adoption.md) already asks for an existing capability, baseline, and done condition. One consumer experiment added a revision-bound assessment step after source screening and grouped outcomes as gap, existing equivalent, outside the project, or needs review. Breadcrumbs has documented guidance for that decision. Its executable adoption of the pilot remains unverified.

In one frozen batch of 33 public leads, the existing screen and pilot agreed on source qualification: three qualified, fourteen awaited primary verification, and sixteen fell outside the broad facet. The project step retained one for the named experiment and routed two to other concerns. Both runs reported zero source duplicates. The result shows the effect of supplying project assessments on this batch. Independent relevance, decision time, cost, runtime adoption and general improvement remain unmeasured.

**Next check:** use a different repository and pre-label relevant gaps independently, then compare missed gaps, repeated recommendations and time to a testable decision. Keep this result with the design question and use the existing appraisal process before assigning a grade or updating chart eligibility.

## Targeted decision-model search, 2026-12-06

Design question: When should a team agent keep working, transfer a decision to a person, or continue independent work while waiting? Existing ledger entries 080, 081, 083 and C-425 cover learned deferral. This search focused on the sequence of choices after the first attempted action fails.

| Queue ID | Primary source | Screen and next check |
|---|---|---|
| Q-P-006 | [Towards Adjustable Autonomy for the Real World](https://doi.org/10.1613/jair.1037), JAIR 17 (2002), [archived abstract v1, June 22, 2011](https://arxiv.org/abs/1106.4573v1) | Abstract screened December 6, 2026. The authors model conditional transfers of control and the team's cost of waiting, and report a deployed research-group assistant. This is an analogy for current agent teams. Appraise the full paper's baseline, costs, and failure cases before rating transfer to modern tools. |

Search record: targeted public web and scholarly search, no date restriction. Query: `mixed initiative autonomy adjustable autonomy costs transfer of control decision making Scerri Pynadath Tambe paper`. Included primary papers with a sequential human-agent control mechanism. Excluded duplicate versions, generic autonomy commentary and papers limited to a single prediction. Checked the repository for the title, author and archive identifier before assigning the queue ID. One new candidate retained for appraisal. No effect size or current-system performance claim was extracted.
