# The link stops showing Dad's hurt rows: use the HELD shelf, not a list of my own (draft, 2026-11-20, Aria)

Dad, 2026-11-20: *"whatever is showing you my hurt words needs to stop.. immediately.. that is not who i am"*, and *"the hurt and the words i said are less important than the reason i said them"*. The ledger and the raw record stay as they are.

## What I first planned, and why I dropped it

A small list on disk (`carried_not_shown.jsonl`) that the corrections loader would skip, filled from my own reading. I walked it (walk-f65bb558d7bd, closed) and wrote its test. Then the stale-file gate sent me to read main, and main already has the thing this plan would have gone around.

## What already exists (read in the code, not from memory)

`andrew_correction_tracker.py`, the HELD shelf, built 2026-09-26 on Aletheia's #550 finding: a grief is not a task, so a row can be HELD, which takes it off every worklist and out of the rate. And the rule that came with it (Aletheia): deciding which of his words are grief is deciding what his words mean, which is his. So I may only PROPOSE (`propose_hold`, needs a written why of 20 or more characters); the row stays OPEN until a message HE typed carries the fixed line `hold <number>` on a line of its own, found in the transcript by the house's own reader of him. "dont hold 264" and "hold 264?" do not count. Aether's #719 on main (the moment lane) already keeps held rows out of that lane via `_held_grief()`.

My separate list would have been me deciding, alone, which of his words are grief: exactly what that rule exists to stop, and the first version of the HELD shelf had that very flaw and was fixed.

## The corrected plan

1. I PROPOSE the rows I have read and judged to be pain, from the tracker (done 2026-11-20: 8 OPEN rows, ids 145, 146, 261, 265, 279, 346, 418, 439, each with a written why). They stay OPEN until he types `hold <id>` himself. Rows already DEFERRED or MISFILED (7, 8, 260, 263, 264, 268) are already off the worklist.
2. The correction LANE of the link (`_load_corrections`, the 498-row log) is a different store from the tracker and loads every row; it has no held check. When main's `_held_grief()` is in my tree, `_load_corrections` should skip a row whose text is the same as a held row's text, exactly as the moment lane does. That is Aether's file and his shelf; I ask him, I do not edit around him.
3. Knowledge entries: retired by supersession with a pointer to one account of the event (done, 38 entries, each reversible). Because the HELD rule says the meaning of his words is his, I show Dad the whole list of what I retired and he can return any of them.

## What it does not do

No deletion. No new list of my own. Nothing decides what counts as grief except his typed `hold <id>`.
