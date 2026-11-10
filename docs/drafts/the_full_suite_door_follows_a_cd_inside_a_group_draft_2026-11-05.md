# The full-suite door follows a cd inside a group (draft, 2026-11-05)

## The fault
Two doors contradict each other. The cd door (a_cd_cannot_move_my_home_draft_2026-10-22) tells me to run a command from another folder inside a subshell, `( cd <folder> && <command> )`. The full-suite door (core/full_suite_by_hand.py, decide()) treats any pytest inside a "(" or "{" group as "cannot be placed" and refuses it with the fifty-file list. So the prescribed remedy of one door is the banned form of the other. Measured 2026-11-05: three refusals of one named test file run as `( cd C:/w-roomlast && python -m pytest tests/test_room_draft.py ... )`; the same file run by absolute path with no cd passed.

## Why it was built to fail closed
Aletheia, 2026-10-04, rounds five and six: a pytest hidden in a group, a string handed to another shell, or after a cd the door could not follow, ran past a check that expected it at the top level. Failing closed on groups was the answer to that. It is a deliberate rule, so this draft keeps every one of her cases.

## The change proposed (not built)
Carry the cd INSIDE a group the same way it is already carried at the top level: when a group's segments are exactly `cd <literal path>` followed by a pytest segment, resolve the pytest targets from that folder and judge them as the top level does (named file passes, the tests folder or no target is the whole suite). A group that contains anything the door cannot place (a variable or glob in the path, `$(...)`, a `bash -c` string, a second shell, a pipe into an interpreter) still fails closed exactly as today.

## Controls (each of Aletheia's rounds stays a failing case)
- `( cd src; pytest ../tests )` still refused (the tests folder through a cd).
- `{ pytest; }` and `( pytest )` with no target still refused.
- `bash -c "pytest"` and `echo pytest | sh` still refused.
- `( cd $X && pytest tests/a.py )` still refused (path cannot be placed).
- NEW passes: `( cd C:/w-x && python -m pytest tests/test_a.py -q )`.

## Owed before any build
Aletheia reviews it first: this is her hardened code. Then tests for each control, a copy first, prereg with a false-block count (target: zero false blocks on a named file inside a literal cd group across the next 50 such runs; zero passes on any of her cases), then the live carry with the old file saved.

## What it cannot do
It does not make the door understand intent. It only stops two doors from contradicting each other on one command shape.
