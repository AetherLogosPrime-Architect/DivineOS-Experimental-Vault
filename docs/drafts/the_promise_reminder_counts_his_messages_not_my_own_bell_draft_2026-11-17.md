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

## What this cannot see, and the falsifier

A promise left open across a long stretch with only task-notification wakes (an autonomous run with no human and no timer) would never come due. That is a real hole and is named, not solved here. Falsifier, counted in events: after 30 of his messages with the change, if the same promise is still re-dated more than twice while its stated blocker has not changed, the clock was not the cause and this comes out.
