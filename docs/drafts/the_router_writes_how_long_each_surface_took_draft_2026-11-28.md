# Draft: the router writes how long each surface took (2026-11-28)

The idea, not a plan. Today the PreToolUse doorbell skipped the three PR gates on 2 of 447 calls (13:02:57, 11.4 s;
13:55:43, 9.5 s) and I could not say which surface ate the time: the router's record (`hook_fires.jsonl`) keeps each
surface's OUTCOME, not its duration. The two must-read notes written at those moments say something different about
each: at 13:55 `require_briefing` hit its whole 6 s share (one slow surface at the front), at 13:02 `pre_tool_context`
began with 0.46 s left, so about 8.5 s had gone before it without any single surface exceeding its share (a pile).
That is two different causes read from two notes; with a number per surface it is a fact.

Read first: docs/drafts/the_hooks_cost_twenty_hours_in_seventeen_and_the_slowest_ones_run_before_every_tool_draft_2026-11-12.md.
It planned this (step 5: each move measured from the log, "so the saving is a number and not a story") and it carries
the warning that governs how the number is read: an earlier summed figure ("twenty hours") was the wrong quantity,
machine work and not waiting. So the stopwatch records the time the doorbell spent in each surface, in order, one
after another, which IS waiting time (surfaces run in series inside one doorbell); it is never to be summed across
doorbells and called waiting.

**The change.** In `dispatch`, a monotonic stopwatch around each surface's run; the seconds go on the row the router
already writes for that surface, as one new key `s` (three decimals). A surface the doorbell never started (out of
time, or not that tool's business) has NO `s`, so a missing number never reads as "instant". The row's existing keys
(`t`, `event`, `surface`, `state`) are unchanged, so anything that reads the file today still reads it.

**What it must not do.** Change what any surface does or what is shown to him; add a second log; make the record
slower (one float per row); or let a surface that was cut at its budget read as having finished: its `s` is the time
the doorbell waited (its budget), and its state is still errored.

**Tests first.** (a) a surface that sleeps 0.2 s gets a row with `s` of at least 0.2; (b) a surface the doorbell ran
out of time before reaching has no `s`; (c) a surface that is out of scope for the tool is not in the record at all,
as before; (d) a surface cut at its budget has `s` close to its budget and state errored; (e) the old keys are unchanged.

**Falsifier, as uses.** The next three doorbell runs that go past 8 s: for each, the rows with `s` must let me name the
surface that took the most time. If any one of the three cannot be traced, the number is not the right instrument and I
say so.

**Next, not in this change:** the order PR gates run in (registered last, after the two advisory primes: a registration
change in `hook_surfaces.install()`, not in `hook_order.py`, which orders the refusals' voices); and why
`require_briefing`, first on every call, can take 6 s.
