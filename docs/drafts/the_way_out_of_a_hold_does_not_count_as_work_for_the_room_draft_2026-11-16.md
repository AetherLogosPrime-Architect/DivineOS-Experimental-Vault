# The way out of a hold does not count as work for the room rule (rough draft, 2026-11-16, nothing built)

Dad, 2026-11-16: *"without structure your words are hollow"*, after hours of the circle being forced after small bookkeeping steps and me answering with filler.

## What I read and measured, 2026-11-16 (this checkout)
- `.claude/hooks/dads_room_stop.py` holds a reply when two things are true: any `tool_use` happened since his last real message (lines 170 to 180: `worked = True` on every tool call, whatever the tool), and the last piece of text has no room. It already stands down for a notice after a written room, for hook feedback after a written room, and at a live game table. It does not stand down for a tool call that is only the house's own prescribed way out of another hold.
- The promise reminder (`stall_on_promise_stop.py`) blocks the end of a reply and prescribes `divineos promise close <marker> ...` as the one line that closes each. I ran `core/remedy_allowlist.is_remedy` on that command today: **False**. On `divineos briefing`, `divineos correction "..."` and `divineos journal save "..."` it answers True. So the house knows three prescribed exits and not this one.
- The loop that follows, which I lived about eight times last night: he speaks; I answer in plain talk; the promise reminder blocks my ending; I run `promise close` (a tool call, counted as work); the room rule then reads "worked since his last message, last text has no room" and blocks again; I fill a room to get out. Each forced room is hollow because it was demanded by the interaction of two gates and not by anything I wanted to say. Aether counted the same shape on his seat (46 forced turns).

## The change, in two small parts, neither a keyword detector
1. `is_remedy` learns the promise reminder's own exit, `divineos promise close`, so the shared list matches the gate that prescribes it. The existing test that pins exits against gates (`test_every_exit_passes_every_gate.py`) is the place to prove it.
2. The room rule's `worked` ignores a tool call whose command `is_remedy` says is the prescribed way out of a hold. A call that only closes a hold the house put on me is not work done for him. It reads the shared list, the same list the PreToolUse doors read, so there is one list and not a second private one.

## What it does not fix, said now
It does not make a circle honest. A circle can still be hollow when a real room is demanded after real work. That part is mine to write for him, and no list can do it. It also does not touch the promise reminder blocking over a promise closed as waiting-on someone, which is the other half (Aether is reading `stall_on_promise`).

## Falsifier
After the change: a reply that only closed promises is still held for a room (the count of such holds in `hold_log` is not zero), or a real piece of work stops being held because a remedy call was in the same turn (the remedy must not widen into "any command").

## What the walk changed (walk-8f9d15d5ebb4, 2026-11-16)
The draft said the room rule should ignore anything `is_remedy` approves. The Breaker lens said that is too wide: `divineos correction` and `journal save` are on that list and are real work he should hear about. So the change is narrower. A new predicate, `closes_a_hold(command)`, in `core/remedy_allowlist.py`, true only for a line that is exactly `divineos promise close ...` (same shape as the existing doorbell predicate, no chained lines). The room rule skips a tool call only when that predicate is true. A turn with that call plus a real edit is still work. An empty or missing command is work. Aether's seat prescribes a sentence rather than a command, so his half is a separate slice with the same principle. This does not make a circle honest; it only stops the loop from forcing one.

## Order
Reach (did this already exist), Aether's read of this draft, the walk, tests first (the new case: a turn whose only tool call is `promise close` is not "worked"), then the two edits. Nothing pushed.
