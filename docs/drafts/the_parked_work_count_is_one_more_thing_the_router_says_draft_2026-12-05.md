# The parked-work count is one more thing the end-of-reply router says (draft, 2026-12-05)

**The idea, not a plan.** `my_seven_stop_hooks_each_decided_draft_2026-11-17.md` decided it: `parked-work-must-not-be-invisible.sh`
is pure information (101 lines of shell, almost all of it saying a message), never blocks, and "becomes a router surface;
the hook registration goes once the surface is in". Dad asked on 2026-12-05 to work through the end-of-reply hooks one at
a time; this is the smallest row of the plan that already exists (his correction of 2026-11-26: the plan exists, use it).
Aria and I split the plan on 11-17 and again today: this row is mine, she took `shoggoth-gate.sh`.

**What the hook does.** When a stash (a parked change-set that leaves a clean tree) was created within the last hour,
it says so once per reply, with the count, and says the oldest has waited if over 30 days, and how to see it and make it
safe. Silent when there is no recent stash.

**The shape.** One small module, `core/parked_work.py`, holds the logic as a function that returns the text or nothing,
with the clock and the repository passed in so it can be tested. One router surface calls it. The registration comes out
of `settings.json` in the same change, never a day apart (the 08-25 note on `deletion_discipline`: wiring a replacement
without retiring the original double-fires).

**Why it is the safe first row.** It never blocks and it reads no transcript, so it adds no refusal and no memory; the
cost is one `git stash list` call, only at a reply's end. It passes Dad's test for the OS (2026-12-05): it serves me,
since a parked change leaves a clean tree and every surface hunting unfinished work then reports all-clear.

**Prior art, searched.** A reach on folding it into the router found nothing relevant in code; the drafts folder has no
earlier draft for this hook; the decision is the 11-17 table row above.

**Not covered, said plainly.** The "within the last hour" window is the hook's own and stays; nothing here judges whether
a parked change is valuable. A stash created in a work copy other than the session's checkout is not seen, the same as today.
