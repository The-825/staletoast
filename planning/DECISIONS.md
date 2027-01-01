# Decisions ledger

One entry per lasting decision, newest last, written the same turn it is made. Everything here is
public. A decision that changes stays in the ledger with a line that starts "Superseded by D-" and
the new number. Never rewrite an entry.

After any change here run `python scripts/decisions_in_hand.py --write`, which refreshes the list in
[AGENTS.md](../AGENTS.md). CI fails while that list is behind.

D-1 to D-11 were gathered on 2026-12-25 from rules already published in this repository. The file
named under Source is still the full rule, and wins if the two differ.

## D-1 · 2026-10-13 · StaleToast owns the evidence, Breadcrumbs owns the how-to
Ruling: This repository owns research and repository assessment, source appraisals, charts, discovery intake and retained leads. Breadcrumbs owns workflow guides, prompts and implementation templates, and reads a pinned export from here.
Why: Readers need one place for the evidence and one for the practice, with one owner for each record.
Source: `AGENTS.md`, `README.md`.

## D-2 · 2026-10-13 · Unselected leads stay in the pool
Ruling: Leads that are not selected stay in the next-round pool with a stable ID, source, version, reason and next check. Keeping a lead is not approval or a recommendation to adopt it.
Why: A lead that disappears gets found and screened again, and nobody can see why it was passed over.
Source: `docs/staletoast-intake-policy.md`.

## D-3 · 2026-11-24 · Only the weekly edition freezes the export
Ruling: Only the weekly Hot 100 edition pull request runs the export freeze or edits the export pin and `exports/`. Record and code pull requests never freeze.
Why: A freeze in every pull request makes them conflict with each other and changes what other sites read between editions.
Source: `AGENTS.md`, "Export freezes".

## D-4 · 2026-11-26 · Intake follows review capacity, not discovery volume
Ruling: The daily limit follows what can be reviewed. Zero is a valid day, and evidence requirements are never lowered to fill a quota.
Why: Adding sources faster than they are read grows a backlog, not the evidence.
Source: `docs/staletoast-intake-policy.md`, "Daily round" and "Why twelve", which hold the current numbers.

## D-5 · 2026-11-27 · The search scope is named
Ruling: Each round records one component of the scope map next to its named gap. The awaiting-appraisal backlog still takes the main effort.
Why: Without named parts, a round cannot show which area is thin.
Source: `docs/staletoast-intake-policy.md`, "Scope components", and `docs/staletoast-scope-map.md`.

## D-6 · 2026-11-29 · A quoted number names its paper version and date
Ruling: A number quoted from a paper names the version it was read from and the date. A later version is a new check, never a silent edit.
Why: A preprint can change its sample, its results and its first-submission year.
Source: `AGENTS.md`.

## D-7 · 2026-12-01 · Safe pull requests get the approval label automatically
Ruling: A ready agent pull request that is green, free of conflicts, cleanly reviewed on its current head and outside the operator-only list is labeled by the workflow. Everything on that list still needs the owner's label.
Why: Routine record work should not wait on a person, and changes to the rules should.
Source: `AGENTS.md`, `.github/scripts/auto_greenlight.py`.

## D-8 · 2026-12-04 · Popularity is never an input to the charts
Ruling: Both charts rank on published rubrics. Stars, freshness and popularity are never inputs, and earlier editions are not scored again.
Why: The chart says what is worth attention on the evidence, which a star count does not show.
Source: `docs/hot100-method.md`.

## D-9 · 2026-12-05 · Rubric weights change only through an approval on record
Ruling: The research-blended weights of the repository rubric's second version were approved. A proposed weight changes no chart until an approval record names who approved it and the live weights match.
Why: The weights are a judgment, so a reader needs to see who made it and on what evidence.
Source: `docs/staletoast-rubric-changelog.md`.

## D-10 · 2026-12-24 · The daily relay runs without the owner as a step
Ruling: One agent finds and records sources, a different agent checks them against the source, and the first agent settles the differences. The owner is not a step in it.
Why: Daily evidence work should not stop when nobody is there to approve it, and a second reader catches what the first one missed.
Source: `docs/staletoast-daily-relay.md`.

## D-11 · 2026-12-24 · Scoring is off, intake is not
Ruling: The relay records evidence in full and gives no scores until the rebuilt rubric is approved. Searching, reading and recording continue, and nothing is removed from the lead bank.
Why: Full records can be scored later without reading the source again.
Source: `docs/staletoast-daily-relay.md`, "Scoring is off for now" and "Intake does not stop".
Superseded by D-13

## D-12 · 2026-12-25 · Decisions are handed over at the start, and a pull request names the one it relied on
Ruling: This ledger starts here. `AGENTS.md` carries a generated list of every decision in force, so each coding tool loads it without being asked. An agent pull request merges only when its body quotes the text of a decision in this ledger that is still in force and says how it shaped the work.
Why: An instruction to go and read a file is easy to skip, and nothing showed whether it had been followed. The check proves a real entry was opened, not that it was understood, so a reviewer still judges whether it fits.
Source: Owner's direction of 2026-12-25, following Breadcrumbs D-99.

## D-13 · 2026-12-26 · Papers are scored by two model families, repositories are not yet
Ruling: Paper scoring is on, with four questions rated 0 to 4. A paper shows no total until two scorers from different model families have rated it without seeing each other's answers and every gap is settled by quoted proof both accept, or by keeping the lower rating. The page shows how many of the four matched. Claiming too much is a warning, never points. Repository scoring stays off until the rubric passes a blind test on repositories. Searching, reading and recording continue, and nothing is removed from the lead bank.
Why: The wording passed a blind test on eight papers, 25 of 32 ratings matched with 24 needed, and it has never been tried on repositories. Two families catch what one misses.
Source: Owner's approval of 2026-12-26, `docs/staletoast-paper-scoring.md`, `docs/staletoast-daily-relay.md`.

## D-14 · 2026-12-26 · Gemini can score papers, and a third rating never changes the score
Ruling: Gemini can be one of the two scorers when Claude or Codex is unavailable. A third model family can add a blind rating when asked. It shows beside the score and never changes the total or the match count, and it never counts when a gap is settled.
Why: Gemini passed the same blind test, matching Claude on 27 of 32 ratings and Codex on 26. A vote of three would let agreement stand in for proof.
Source: Owner's request of 2026-12-26 for a backup and an optional third reviewer, `docs/staletoast-paper-scoring.md`. Takes effect when the owner approves the pull request that adds it.

## D-15 · 2026-12-26 · Agent pull requests merge themselves in a trial through January 31, 2027
Ruling: Through January 31, 2027, Pacific, the owner approves only changes to the merge rules, automated checks or agent rules, deletions and renames, and secrets, deploy settings, database changes and new dependencies. Every other agent pull request merges once its checks pass and Codex reviewed that exact version with nothing unresolved. A line this ledger adds to the generated list in `AGENTS.md` is not an agent rule change during the trial. `ci-kit/` and `scripts/` count as merge rules and checks, and stay with the owner after the trial too, as do the tests that guard the merge gate. The other tests beside the code they cover do not: they change with the code, and the review reads both. After the last day the list change needs the owner's label again, unless a later ruling extends it.
Why: Recording a ruling should not need a second approval of its own copy, and the label was often missed because nothing looked again once the checks passed.
Source: Owner's decision-card answer of 2026-12-26, "Trial through January 31". The list exception and the line about tests are the agent's reading, put to the owner with the pull request. `.github/workflows/auto-greenlight.yml`, following Breadcrumbs D-102.

## D-16 · 2026-12-30 · Codex scores on its own days, and Sunday settles the week
Ruling: Reading research in full is ongoing and does not stop when the first queue ends. Claude reads new papers on weekdays and older ones on Monday, Wednesday and Friday. Codex reads and scores the same papers blind on Tuesday, Thursday and Saturday, and the two are compared and settled on Sunday. Four papers a day is a goal, never a quota. Codex gets its papers through its own list, not through GitHub issues.
Why: Both readers were Claude, and two readers from one family can miss the same thing. Requests on issues never reached Codex.
Source: Owner's direction of 2026-12-30, "let's make it our goal of 4 rather than a quota". Weekday reading of new papers and the way the list works are the agent's reading of it. `docs/staletoast-daily-relay.md`, `docs/staletoast-paper-scoring.md`.

## D-17 · 2026-12-31 · The weekly chart restarts for papers only
Ruling: The weekly Hot 100 restarts once eight papers are scored, and each new edition judges papers only. The repository chart is carried over from the 2026-12-04 edition, and the page says so, until the scoring questions pass a blind test on repositories.
Why: The eight papers were finished on 2026-12-31. Ranking repositories with questions that have not been tested on them would publish an order nobody has checked.
Source: Owner's approval of 2026-12-28, "Yes to all four", which included "papers only". Carrying the old repository chart over instead of hiding it is the agent's reading. The research chart still ranks on `research-evidence-v1`. The four-question paper scores do not rank it. `docs/weekly-hot100.md`, `docs/hot100-method.md`.
