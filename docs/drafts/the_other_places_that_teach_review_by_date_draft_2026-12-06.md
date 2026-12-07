# The other places that still teach "a review is set by a date" (draft, 2026-12-06)

Follow-up to #865, which fixed three teaching pages. Aether's cold read of #865 found the same retired wording elsewhere; I counted it on my own seat and it is here too.

## What is still wrong

Counted by grep on my live tree after #865's wording went in:

- `src/divineos/cli/prereg_commands.py` line 5 (module docstring: "schedules a review date. The review date fires...") and line 290 (the help text of `prereg overdue`: "List pre-registrations whose review date has passed"). So `divineos prereg overdue --help` itself says a review is set by a date.
- `src/divineos/cli/loadout_commands.py` line 580, and `LOADOUT.md` line 5182, which that file generates: "pre-regs whose review date has passed". Editing the generator and regenerating is the fix, not editing LOADOUT.md by hand.
- Aether's seat also has `docs/readme/what_holds_it_up.md`; mine has no such file.
- `docs/retired_rules/` has ten entries and none about review by date, so nothing stops the wording returning. The check script `scripts/check_retired_rules_not_served.py` only guards what is registered there.

Dad's rule, 2026-10-16 refined 2026-11-09: a review falls due after a named number of uses; elapsed time may be recorded beside it, never as the only measure.

## The change (not built)

One small piece: the wording in the surfaces a reader is taught from (the help text of `prereg overdue`, the loadout generator and the `LOADOUT.md` it makes). The `docs/retired_rules/` entry for "reviews are set by a date" is Aether's to write (his miss in November, his offer tonight): he sends the wording and I check that a planted copy of the old sentence trips it and a reworded one does not pretend to. His one line in `docs/readme/what_holds_it_up.md` is his seat's.

**Left out on purpose** (Aether, 2026-12-06 about 1 AM): the module docstring at the top of `prereg_commands.py` (line 5) and three places in `core/pre_registrations/` (`__init__.py`, `store.py`, `summary.py`) that describe a ledger-scheduled review date. They are code comments, not teaching pages; no reader is taught from them. The falsifier below does not count them, and says so, or it would fail on text it was never meant to catch.

## What it must not do

- Change behaviour. These are strings and a register entry. `prereg overdue` must still list the same things.
- Hand-edit `LOADOUT.md`. Change the generator and regenerate, or the next generation brings it back.
- Add a keyword detector. The register entry is the house's existing guard, which catches copies and not paraphrases, and says so in its own output.

## Falsifier

After it lands, a grep of the teaching surfaces (the help text of every `prereg` command, the loadout generator and `LOADOUT.md`, the skills, `CLAUDE.md`, the readme pages) for the date wordings (`review date`, `review-days`, `date has passed`, `over 30 days`) finds only the register entry itself. Code comments in `core/pre_registrations/`, the `prereg_commands.py` module docstring, and historical drafts and letters are outside it. If a live teaching surface still carries it, the fix is incomplete. The control: the same grep before the change finds the four surfaces above, so it can see them.

## Status at midnight, 2026-12-07 (night shift)

Reach open: reach-8551c0ec9e64 (no prior art on the code and git axis; the prior art on the prose axis is #865 itself, which this follows). Council walk walk-a5e7a3f115d8 closed, eight lenses; its findings that shaped the plan: fix the generator and not the generated page (Dawkins, Lovelace), prove "wording only" with a test that pins the listing path (Dillahunty, Feathers), and name the real option in the help line (Dennett). Test file first, then the edits to `prereg_commands.py` line 290 and `loadout_commands.py` line 580, then the one `LOADOUT.md` line that the generator writes.

## Done, 2026-12-07 about 12:10 AM

The help text of `prereg overdue`, the generator line and the one `LOADOUT.md` line: commit e4463fb39 on my branch, five tests, 78 passing with the prereg and loadout tests around them. The wording says both, uses first and older rows by date, because `store.py` still makes a row filed without a count due by its date (Aether counted 17 of his 35 open rows that way).

## Next piece, agreed with Aether (about 1 AM): the seven places the register scan reaches

Found by running Aether's proposed register patterns over the checker's own scan list on my tree: `README.md:159` (a teaching page: "scheduled review date"), `src/divineos/cli/knowledge_commands.py:1082`, `src/divineos/core/pre_registrations/__init__.py` lines 6 and 15, `store.py` line 5, `summary.py` line 62, and `src/divineos/core/task_belt.py:134`. Decision, his and mine: reword each to the true sentence, no baseline file and no `RETIRED-RULE-OK` markers; a baseline or a marker is a list of places allowed to keep teaching the old thing. His register entry waits for these, so the entry and a tree that passes it arrive together.

`task_belt.py:134` is different in kind. It is not a stale comment: `unified_todos._prereg_todos` computes `overdue_days` from the date for every open row and `_is_due` calls a row a task when that is above zero, so the belt decides by date alone while the store's `get_overdue_pre_registrations` decides by uses for rows filed with a count. Until the belt is fixed (its own piece: the belt asks the store which rows are due), the comment must say what the code does: it goes by the date for every row, and that is a known gap.

## Not done

The seven rewordings and their test; the register entry (Aether's); the belt fix (its own piece, tests first).
