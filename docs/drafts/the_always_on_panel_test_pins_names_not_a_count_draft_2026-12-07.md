# The always-on panel test pins names, not a count (draft, 2026-12-07)

Prior art: `reach` (reach-8273394c3912) surfaced only the unrelated `expect` command, and a search of the drafts for always-essential found two drafts that mention the always-on character budget (the landing line, and the identity surface chunk cap) but none that talks about pinning the panels. The test's own docstring in `tests/test_multiplex.py` carries the history: it was updated for the 8th panel (2026-08-18), then for the 9th by a merge (2026-08-24), and stale again at the 10th, `system_i_live_in` (the two maps panel), found 2026-12-07 when the carry of the survival panel ran the neighbouring tests.

## What is wrong, measured

`test_eight_always_essentials` asserts `len(always) == 9` for each context; the real set is ten: component_register, identity, active_threads, relational, compass, inheritance, survival_link, husbandman_work, system_i_live_in, owed_fixes (printed through `build_panels` for all six contexts, 2026-12-07). The failure message says "Expected 9 always-essential panels, got 10" and never which panel arrived. The same test failed identically with and without my survival-panel carry, so it was stale before it.

## What it does

Pins the panels by name. If one is added or removed, the failure names it. A small control test shows the comparison finds an added and a removed name. The old count test is replaced, and its history stays in its docstring because that history is the lesson: a number that describes a set two people can both extend goes stale without anyone editing it.

## What it must not do

Change what any panel is or says, or add a panel. Weaken the check: it must still fail when a panel is added or removed, now with its name in the message.

## Falsifier

After the change the test passes on the ten names, and planting an extra or a missing name in the control makes the comparison report exactly that name. If adding a panel no longer fails the test, the pin was made weaker.

## Not done

Nothing built. Walk first.
