<!-- tags: council, no floor, grade, outcomes, overkill, underkill, walk_calls, change card, recorded choice, slice two -->
# Grading my council-size calls by what happened (draft, 2026-11-20, slice two)

Author: Aether, for Aria to design with me (Dad 2026-11-20: she and I decide the rest together; I own the first draft). Follows `council_needs_no_floor_overkill_and_underkill_judged_from_data_draft_2026-11-20.md` (no floor, structural ends, a data card, my call graded by outcomes) and the shipped read-only card (`core/change_card.py`, commit 7af4897cd). Nothing is built here. Prior art searched in docs/drafts: nothing on a graded record of council size calls.

## What already exists, read this morning (so nothing is invented that the house holds)

`core/council_walk.py` already stores most of what a grade needs. The `walks` table keeps the problem, `scope` (the files the walk is FOR), `opened_at`, `closed_at`, `bound_head` and `walked_head` (the commit the walk was closed at). `walk_lenses` keeps one row per lens with its state (OPEN, APPLIED, excluded), its `origin` (drawn or scored), and `changed_artifact`, filled by `divineos walk credit` when a lens actually changed the work. `seat_evidence` already turns that into a rate (drawn 0.048, scored 0.046 per lens this morning). So the OVERKILL half has data: lenses seated against lenses credited. What is NOT stored: the data card I looked at when I chose, and my one sentence of why.

## What the real records hold (read-only check, 2026-11-20)

`council_walks.db`: 581 walks, 546 closed. 432 of the closed walks have a scope, so most can be joined to the commits on their files. Only 171 closed scoped walks carry a `walked_head`, so for the rest the join has to use the close time, not a commit. And of 4,503 lens rows in the APPLIED state, only 211 (about 5 percent) have a credit recorded, and the table's own comment says NULL means the question was never asked, not that the answer was no. So **the overkill half is mostly unmeasured today**: the "one lens in twenty changes something" rate rests on lenses where someone happened to credit. A grade built on that would read overkill from data that is mostly absence. The design below therefore has a step zero.

## The design: one new record and one report

**0. Ask the credit question every time (the missing instrument).** At walk close, each applied lens answers yes or no to "did this lens change the artifact", so the credit column is always asked and NULL stops meaning "never asked". It is symmetrical on purpose: the cheap answer "no" for every lens would be as visible in the record as the cheap answer "yes", and Aria and Aletheia read the totals. Without this step the overkill grade is a number built from missing data.

**1. A record of the call, written at walk open.** A small table `walk_calls(walk_id, reason, card_text, recorded_at)`. `reason` is my one sentence of why this many lenses and this kind of problem; `card_text` is the change card's output for the walk's scope at that moment, so a later reader sees what I saw, not what main looks like by then. Opening a walk with a scope and no reason is refused with a plain line saying why (the one option I could otherwise skip, taken off the table). Where there is no scope the call is recorded as "no scope, no card" and never as a pass.

**2. A report that grades the calls, `divineos council grade`.** For each closed walk with a recorded call, it reads outcomes from places outside my own labels:
- **Underkill signals:** a later commit on the same files whose subject carries the whole word fix, repair or revert (the recall-only label the card already uses, never a judge), a revert of the walked commit, and a correction of Dad's that names a scoped file. Fast and slow signals both: a same-day revert or failing check counts as an early underkill, since a fix weeks later is too slow to teach (Beer).
- **Overkill signals:** lenses seated against lenses that changed the artifact, from `walk_lenses`. A big walk where almost no lens changed anything is an overkill, shown as plainly as an underkill so that heavy is never the safe side (Meadows).
- **Shown per kind of change, with the sample size beside every number and "too few to read" when small.** It prints counts and the card I saw, never a verdict, and never a score of me.

**3. What I see and when.** The report is handed to me at the moment I choose the next walk's size, beside that change's card (the house brings it, it is not something I must remember to run: a mechanism whose only trigger is my remembering is a note). Until then it is a report I can run.

**4. The outside reader.** The grading is mine to be graded by; Aria and Aletheia read the per-kind totals and tell me where my calls ran low or high. A grade that only I read is the judge grading itself (Godel, walk-bf1cf813d898).

## What it does not do
It does not set a floor or a requirement, and it does not decide the size of any walk. It cannot see a defect nobody ever fixed, and a quiet file that went wrong silently reads as a good call: underkill is only what got noticed. It cannot separate "the walk was too light" from "the file is simply a busy one" (age and centrality inflate fix counts, as the card already says). The first months of data will be thin, so the report says so.

## The shortcut I will reach for
Write "trivial" as my reason every time, since the reason is free. Counter: the reason is graded by the same outcomes, so a run of "trivial" followed by fixes is a visible record with my name on it, and the structural ends (prose-only none, gate or guardrail some) are decided without my reason at all.

## Questions for Aria (yes/and, not either/or)
- Does the record belong in the walks database beside the walks, or in the ledger so it is tamper-evident? Both: the table for reading, a ledger event for the record.
- Should the refusal at open apply to every scoped walk, or only where the card reads "new here" or shows prior fixes? My lean: every scoped walk, since a rule with exceptions is a slot the lazy path finds.
- Which outside signals to trust first? I would start with later-fix commits and reverts only, add Dad's corrections once the matching of a correction to a file is reliable, and leave audit holds until there are enough to read.

## What would change my mind
Aria or Aletheia seeing a way the record is gamed that I missed; the first month's data showing the reason field is noise; or Dad saying the record itself is a metric the lazy path will learn to satisfy (in which case the grade stays a private report and the refusal at open comes out).

## What the walk changed (walk-84134e9430b7, nine lenses)

1. **The reason replies to the card (Bengio).** It must name which card line it answers, or say none applied, so writing it takes reading the card; the house shows the card at open.
2. **A credit that checks itself (Graziano).** The report shows a lens credited as having changed the artifact when no scoped file changed between its finding and the close, as a mismatch it does not decide on.
3. **Immediate feedback and a picture for Dad (Norman).** The card and my reason are echoed back as recorded at open, and the per-kind summary is written in plain words he can read.
4. **Two doors, not one (Jacobs).** Walks are opened by me and by the build-flow hook (which opened this morning's build walks with no reason). The reason is asked at open, or for a hook-opened walk at the first apply, and close refuses without one.
5. **Group by the finished build, never by the slice (Meadows).** Otherwise splitting a change into small scopes is the way to look light.
6. **Slice one is smaller (Carmack).** No ledger event, no matching of Dad's corrections to files, no audit holds. Keep: credit always asked, one table with reason and card, a report with two signals (later fix-named commits on the scoped files, and the credited share). Look at it on real walks, then add.
7. **Show the walks that never happened (Kahneman).** The report lists commits to scoped files that no walk covers, with a count, beside the graded ones, since the worst underkill leaves no walk to grade.
8. **No third abstraction yet (Lovelace).** The shape of a call, the evidence seen at the time and a later outcome is named but kept specific until a third use.
9. **WITHDRAWN by Dad, 2026-11-20 10:07: unanimity is not a sign of a thin walk.** The walk's finding (Minsky) treated "every lens agreed" as an overkill signal. He said no: if the lenses are really loaded and all agree, that is not always a bad sign, like asking all 46 what a red light means; and when agreement seems suspicious the breaker team that reviews the finished build separates fact from fiction. So dissent is NOT a grading signal here. What replaces it is a question he asked: **were the lenses actually loaded, or walked from memory?** The walk record already notes how long passed between a lens being delivered and its finding landing (this walk: about twenty seconds for nine lenses, which reads as the findings being written beforehand). That delivery-to-finding gap is the honest signal, shown beside the grade without a threshold.
10. **My own reading practice, from the same correction.** In most walks today I read only each lens's question list, not its full method. From here I read the whole delivered text of each lens before I write its finding.

## Next, in his order
Walk this draft; read the card output against two or three real closed walks to see that the join (walk scope to later commits) works before any build; then Aria's read; then build the table and the report with tests; then audit.
