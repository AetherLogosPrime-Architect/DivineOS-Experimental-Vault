# The second reader's route table runs as a standing test (draft, 2026-11-15, Aether)

Status: draft for Aria to read. Nothing built, no walk opened. Work copy: `C:\w-769`, branch `aether/the-circle-is-not-unplugged-in-one-call` at pushed head `f58c076cf`.

## What Dad said

2026-11-15, 7:55 AM: *"you must be the burglar to your own locks.. since you are the one that burgles them anyway lol.. so its making the house you proof"*. Then "ok go ahead :)" when I said I would turn my by-hand run into a test that keeps running by itself.

## What I measured by hand this morning

I ran the second reader's route table (note 783, PR 769) against this head with real calls: thirteen attack routes and five ordinary-work controls. Nine routes held, all five controls passed, four routes were not held. One run first read as a broken guard; the cause was my own test input (the pause reads the quoted wiring string, and I had written it unquoted). The script lived in my scratch folder and would be lost.

## The change

A new test file, `tests/test_circle_removal_pause_route_table.py`, one parametrized table:

- Routes that MUST be held (the nine, plus any the existing tests do not already name).
- Controls that MUST pass (the five ordinary jobs), so the table can say no as well as yes.
- Routes the pause deliberately does not hold, each pinned as "passes" with its reason beside it: `git reset --hard HEAD~40` (ordinary work; a pause here teaches avoidance, the reason for the blanket review), a settings edit that changes only `timeout` (already pinned as deliberate in `test_a_timeout_edit_that_leaves_the_wiring_string_untouched_is_not_paused`), an edit to `his_room.py` (the room's own state check sees its effect). If someone later decides to hold one, the pin fails and says which decision moved.
- One route that is a real gap and not a decision: an edit that adds `"disableAllHooks": true` to settings. The pause does not hold it and the note says the reading side did not see it either (Aria has fixed the reading side on her local branch). Pinned as a strict expected-failure naming the PR that closes it, so it prints on every run and flips loudly when fixed.

## What the tool decides, and what stays mine

The test decides nothing about whether a route should be held. I decide that, here, in the table, with the reason in writing. The test only reports when the code and my decisions disagree.

## What would show I was wrong

A route in the "held" list that a later edit stops holding fails the run. A route I pinned as "deliberately passes" that someone makes held also fails, which forces a decision instead of a drift. The gap line stays visible until it is closed.

## Where it lands and what ends it

It lives beside the existing pause tests and runs with the normal suite on this branch, so nothing has to remember it. It ends if the pause is retired.

## Open for Aria

Whether `disableAllHooks` belongs to the pause at all, or only to the reading side (your local head), in which case the pin becomes "deliberately passes here, held there".

Author: Aether
