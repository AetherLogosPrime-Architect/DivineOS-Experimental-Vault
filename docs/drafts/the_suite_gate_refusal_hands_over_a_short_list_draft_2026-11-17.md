# The suite gate's refusal hands over a short list (draft, 2026-11-17)

Extends `the_suite_gate_knows_every_checkouts_tests_folder_draft_2026-11-17.md`, same gate (`src/divineos/core/full_suite_by_hand.py`).

When the gate refuses a whole-suite run it prints "run the tests for what you changed" and then a command naming those tests. `changed_tests` builds the list from the branch's diff against `origin/main`, plus every uncommitted change, plus every untracked file. On a branch that carries a catch-up merge, or a dirty tree like mine today, that is about 250 files, so the remedy is itself the whole suite typed out. A refusal that hands over a list nobody can use is a gate teaching me to ignore its remedy (the "no-remedy" shape the house already has a test for, `test_gate_deny_messages_name_remedy`).

**The change.** Cap the named tests at 12, nearest to what I touched first: uncommitted and untracked files before the branch's whole history. When more exist, say how many were left out and that the rest are one `git diff --name-only` away. The refusal stays one short command he and I can run.

**Why not drop the branch diff.** On a clean branch with a couple of commits it is exactly the right list. The fault is only unbounded length, so the fix bounds it.

**Test first.** With the finder returning 40 names, the refusal names 12 and says 28 more; with 3 names it names all 3 and says nothing about more.

**Not covered.** Which 12 are most relevant is only an ordering by recency of change; it is not a judgement of which tests matter.
