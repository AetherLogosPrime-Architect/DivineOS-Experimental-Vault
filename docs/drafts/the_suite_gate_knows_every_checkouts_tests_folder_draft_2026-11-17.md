# The suite gate knows every checkout's tests folder (draft, 2026-11-17)

Extends `the_full_suite_is_the_pushs_job_draft_2026-10-03.md` (same gate, same walk lineage).

Dad has said six times that the whole test suite is the push's job (06-05, 06-09, 06-10, 06-24, 09-22, 11-12, and again today). The gate for it is `src/divineos/core/full_suite_by_hand.py`. Today I ran `pytest C:/w-bell/tests` for 41 minutes and the gate said nothing.

**Why it slipped.** `_points_at_everything` resolves the target and compares it to two places: the repository the gate stands in, and the folder the shell stands in. A work copy (`C:/w-bell`) is a third place, so its tests folder looked like an ordinary path and the whole-suite check came back "no". The same holds for any worktree, which is exactly where I do bell and catch-up work.

**The change.** A target counts as the whole suite when it resolves to a folder named `tests`, or to the root of any checkout (a folder holding both a `tests` folder and a `pyproject.toml`), wherever that is. Named files and `::` test ids inside such a folder still pass. This is structure, not a reminder: the option of walking past by changing the path spelling goes away.

**Not covered, said out loud.** A folder under another name that happens to hold tests, and a script that calls pytest itself. Another branch (`claude/fix2-810-2026-11-04`, 169 added lines on the same file) edits this file too, so the change is kept to one small function to merge cleanly.

**Test first.** A tmp checkout with its own `tests` folder: `pytest <other>/tests`, `<other>/tests/` and `<other>` are refused; `<other>/tests/test_one.py` passes.
