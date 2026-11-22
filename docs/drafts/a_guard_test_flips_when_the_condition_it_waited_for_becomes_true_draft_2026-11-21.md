# A guard test flips when the condition it waited for becomes true (draft, 2026-11-21, Aether)

**Status: DRAFT, small.** Follow-up to `the_listener_settings_catch_up_with_what_is_committed_draft_2026-11-21.md`.

## What happened

`tests/test_own_words_link_settings.py` has a guard that pins the listener's worklist lane to a placeholder, with a docstring saying so "until show handles worklist ids". Aria's commit `9049c9ab1`, carried as `b6be92ca0`, makes `divineos show` open `worklist-<id>`. I then changed the lane to name the show command (commit `cc2e8ccb2`) and committed without re-running the tests after that edit: my last run had been before it. A clean checkout of the commit caught it: that guard fails there, because it still pins the old condition.

## The change

The guard flips with its own reason: the lane names `divineos show`, and the test PROVES the door opens that shape instead of assuming it: an id that does not exist is refused as a missing row, never as a bad shape. Same purpose as before (never name a door that cannot open its row), now stated as a check that can fail in both directions.

## Prior art

The guard and its reason are Aria's (2026-11-08) and the extension is hers; nothing else covers this.

## Limit

The lane test reads the real worklist store, so the "missing row" check depends on that store being readable; if it is not, the error message differs but is still not the bad-shape message, which is the only thing the test asserts.
