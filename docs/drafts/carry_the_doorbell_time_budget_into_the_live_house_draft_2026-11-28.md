<!-- tags: hooks, doorbell, router, time budget, event budget, dispatch, could-not-run, live house, carry, cherry-pick, fired record -->
# Carry the doorbell's time budget into the live house (draft, 2026-11-28)

Author: Aether. The idea, not a plan. Dad's rule (#862): *"NOTHING is to even push to github without it being FULLY WIRED UP.. PLUGGED IN AND WORKING LIVE"*. The budget was built and tested in the main-based checkout (commit 4db91cba4: 9 tests, 941 hook tests green) and has never run in the house I live in. This is the carry, so the first thing that runs it is my own doorbell.

## What it is
Every surface in the router runs in a worker thread with a budget (4 s, PreCompact 240 s) and the doorbell has a budget for the whole event, each below that event's own limit in `settings.json`. A surface that overruns is reported could-not-run by name, never a pass; the surfaces after it still run; when the event budget is spent every surface not reached is named. The honest limit is in the code: a thread cannot be killed, so a late surface is abandoned and may finish in the background.

## What is different here
The live router already carries a fires-recording (`fired`, `_record_fires`, `hook_fires.jsonl`) that the main-based copy does not. The merge must keep both and must record a late or raised surface in the fires list too, so the instrument that can see every surface still sees the ones the budget cut.

## The first attempt, and what it taught
`git cherry-pick -n` left conflict markers in `hook_router.py`, which made the live doorbell unimportable for a few minutes (every PreToolUse and PostToolUse surface went inert). I resolved it by restoring the file to the working version and redoing the carry in the order the build flow asks. A merge in the doorbell's own file should be tried on a copy first.

## What this does not do
It does not change any surface's decision. It does not touch the Stop doorbell's registrations (Aria's half).

## What would change my mind
A live surface that depends on running past 4 s (a model load, a subprocess) and now reports could-not-run on every call: that would be a budget set below real need, found by the hook-fires record, and the fix is a per-surface budget, not removing the budget.
