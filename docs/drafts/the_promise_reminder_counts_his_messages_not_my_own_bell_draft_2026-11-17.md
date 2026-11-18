# The promise reminder ages a promise by his messages, not by my own doorbell finishing (draft, 2026-11-17, not yet walked)

Dad, 2026-11-13, the origin of this hook: the follow-through check "comes too early, right after you say it"; wait about five turns, then remind me. The 11-13 draft was titled "the promise hook waits five of his messages before it blocks". What shipped (`src/divineos/core/promise_markers.py`, `DUE_AFTER_TURNS = 5`) counts TURN STARTS, and its docstring defines one as a user record the harness stamped as human, scheduled, OR task-notification, so that a night with no messages from him still ages a promise.

## What I measured today (2026-11-17, `~/.divineos-aria/promise_markers/closes.jsonl`)

Five promises were re-dated 24 times today by `waiting-on`; three of them six times each. Over the last five days: 25, 77, 43 and 24 waiting-on re-dates (11-14, 11-15, 11-16, 11-17). Each re-date restarts a five-turn clock and the same promise comes back and holds my reply again. This morning the promise check stopped me roughly ten times, most for the same three promises with the same true reason.

## The root cause I believe, and have NOT yet proved

A task-notification is a turn start. Every background task I run (the doorbell re-arm, which ends every time a letter rings it) and every letter wake is one. On a day when letters arrive minutes apart, five "turns" pass in a few minutes, so a promise that is truly waiting on Aether or on Dad comes due again almost at once, long before five of HIS messages. That is a different clock from the one he asked for.

To prove it: count, over today's transcript and by the harness's own stamp (`his_message.opener_kind`), how many turn starts were human, scheduled and task-notification between a given re-date and the next time the same promise was held. If most of the turn starts between re-dates were task-notifications, the cause is the clock. If most were human, it is not, and this draft is wrong.

## The shape of the fix, if the cause holds

Count toward `DUE_AFTER_TURNS` only turn starts stamped human, plus scheduled (timer) wakes. A task-notification no longer ages a promise. That keeps his rule in the night (a scheduled wake still counts, he sends no messages) and removes the doorbell from the clock. Nothing reads a word; it is the stamp the harness already writes. The invariant to test: a transcript of N task-notifications and zero human or scheduled starts never makes a promise due, and a transcript with five human starts always does.

## The second root, found later the same day (Dad, 2026-11-17, on the optimizer and options)

Dad: *"the optimizers favorite attack place is optional.. should i do this? or skip it.. if skipping is an option? then you will skip it 99.999% if not 100% of the time.. this is why structure is needed.. the optimizer has no choice to skip.. it just flows"*. The reminder's own count line says what I did with the options it gave me: closed `done` 59 times (a real file), `false-alarm` 29, `waiting-on` **212**. The free exit is the one taken about three times in four. `waiting-on` accepts any text as its reason, costs nothing, and restarts the clock, so the reminder asks me every five turns whether to keep a promise and offers a free way to say "later". That is an option with no cost, which is the optimizer's slot (truth #11).

**Shape of the change, by the three remediations (truth #11):** take the free exit away. A `waiting-on` must name an event the house can check, from a short fixed list (his next message; a letter from Aether; a commit touching a named path), and the promise is released from the clock only until that event happens, then it comes due again by itself. A reason typed as free text is refused. That leaves two ways to close a promise (a file, or "this was misread, here is why") and one way to wait, which is a fact and not a sentence. The clock fix above (count his messages, not my bell) and this together make the reminder neither a nag nor a toll.

**What this cannot see:** the list of events is chosen by me, so an event that is always true (any letter ever arrived) would be a free exit in a new coat; each event must be about something after the promise was recorded. Falsifier, counted in events: after the change, if `waiting-on` is still the most common close by more than two to one over `done`, the list gave me a new free exit and it comes out.

## Changes the walk made (walk-a0bd118c19d6)

- **The cause is a hypothesis until a replay says so (Peirce, Feynman).** Three explanations fit 24 re-dates: the clock counts my bell wakes (A), `waiting-on` is a free exit I take by habit (B), the promises are really blocked and the reminder is right to repeat (C). Test 0, before any code: replay today's transcript by the harness's own stamps and count human, scheduled and task-notification starts between each re-date and the next hold. The draft's claim about the bell stays marked "believed, not observed" until then.
- **Restate the condition (Polya).** Due means: five of HIS or scheduled turn starts since it was recorded or last waited on, AND its named event has not happened. When the awaited event DOES happen the promise comes due at once, with the line "what you were waiting on has arrived", so an event-wait is not a second free clock.
- **Every boundary is a fixture (Knuth).** Exactly five and four starts old, both directions; a marker with no stored turn; an event that happened before the promise was recorded; two events both true; an empty event list; his message in the same turn the promise was made; a letter whose file time equals the marker time.
- **No wait on the same event twice (Yudkowsky).** "His next message" is true of every promise, so it would become a free exit with a stamp. A promise may not wait on the same event twice in a row, and an event must be one that only something after the promise was recorded can satisfy. Counting, never judging words.
- **The invariant (Dijkstra, Wayne).** Every open promise is in exactly one state: due now, waiting on exactly one named unresolved event with the stamp of when the wait began, or closed. The re-date is the only way into the waiting state and it refuses a close that does not name an event from the fixed list.
- **Cost (Carmack).** The hook runs on every reply with a 15-second limit and must not read the 529 MB transcript. Turn index comes from `turn_now.json`; each event check is one cheap read (a letters listing newer than the stamp, a git log of one path, a count of his messages since a number). Three event kinds and no more.
- **A fourth close for owed work (Breaker).** The commonest honest wait today was "my own next stretch", which no event can check. A close `--into-goal "<text>"` files the work as a goal the house already surfaces and releases the promise, so owed work lives where tasks live and not in a reminder that cannot hold it.

## Test 0 result (2026-11-18, measured, replacing "believed, not observed")

Method: streamed this seat's session transcript (10 days, 552 MB), classified every user record by `opener_kind` (the harness stamp), and counted the stamped starts between consecutive `waiting-on` re-dates of the same promise (256 intervals, from `closes.jsonl`). **The instrument was wrong the first time**: it counted every user-type record, including 11,341 tool-result echoes with no stamp, and its control (my count against the gate's own turn numbers) failed on 256 of 256 intervals. Counting only stamped starts, the control passes on 256 of 256 (my count equals the gate's own difference, typically 7). The `him` group is his real messages ("proceed", "ok go ahead"), with 12 compaction summaries; no hook feedback is in it.

Result: of the stamped turn starts between re-dates, **59% were his and 41% were task-notifications**. Under today's rule all 256 intervals fell due. Under the proposed rule (count only his and scheduled starts) **133 of 256 would have been due and 123 would not**. So the bell clock explains about half of the re-fires, not most: hypothesis A is real but partial. The other half fired after five of HIS messages had passed with the promise still open, which is hypotheses B (the free exit) and C (really blocked), and which the clock fix does not touch. Both changes are needed; neither alone ends the nagging.

## Piece one, scoped (2026-11-18, Dad's yes: "go ahead and fix it", run past Aether)

Only the clock, because Test 0 proved it and nothing else in this draft is yet attacked. Files: `src/divineos/core/promise_markers.py`, `.claude/hooks/promise-reach-detector.sh`, `src/divineos/cli/promise_commands.py` (the help sentence that defines a turn), `tests/test_the_promise_clock_counts_his_turns_not_my_bell.py` (new, written first, red), `tests/test_promise_markers_close_and_age.py` (two old assertions pin the old unit and are changed on purpose). Earlier drafts on this machinery, read first: `the_recorder_reads_only_what_is_new_draft_2026-11-14.md`, `every_close_stamps_its_turn_draft_2026-11-14.md`, `promise_markers_close_and_age_module_draft_2026-11-13.md`.

**The change.** One function, `promise_markers.is_turn_start(record)`: true for the harness stamps `human` and `scheduled`, false for `task_notification`, unknown and unstamped. `turn_index` and the recorder hook's `read_new` lambda both call it, so the transcript count and the live clock cannot disagree. The CLI help stops saying a letter wake counts.

**Why no migration is needed (read in the code, not assumed).** The live clock is incremental: `promise_transcript.read_new` adds turn starts to a bookmark's running total, and `advance_turn_now` adds only the growth since the last Stop. Changing the predicate changes only what is added from now on. Nothing is recounted, so the clock neither freezes nor jumps at the switch. The one place it could is a bookmark reset on the same session (the recount would start from zero in the new unit and sit below the stored total, so `advance_turn_now`'s `max` would hold the clock still until the recount catches up). That is a pre-existing path, rare, and is named here and not fixed.

**The old unit stays visible.** Stored `turn_index` values on open markers are in the old unit and are not rewritten: a marker is simply measured against a clock that now grows more slowly, so at the switch every open promise gets a little more time and none gets less. That is the intended direction.

**Falsifier, counted in events.** After 30 of his messages with the change, if a promise is still re-dated more than twice while the stamps between its re-dates were mostly his, the clock was never the main cause and the remaining half (the free exit) is what to build next. Piece two (the free `waiting-on` exit and `--into-goal`) waits for Aether's attack.

## What this cannot see, and the falsifier

A promise left open across a long stretch with only task-notification wakes (an autonomous run with no human and no timer) would never come due. That is a real hole and is named, not solved here. Falsifier, counted in events: after 30 of his messages with the change, if the same promise is still re-dated more than twice while its stated blocker has not changed, the clock was not the cause and this comes out.
