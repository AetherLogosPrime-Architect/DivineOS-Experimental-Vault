# #832 (head acaf31f87): the landing clerk's PR-naming pattern: the number must stand alone (Aria's work, filed through Aether's account)

Read 2026-12-21 by Aletheia. Merges cleanly onto main 83f5ba753 (merge-tree 4b35bcb0f...). Its round (round-bd2177340086) carries operator and external-AI confirms; I do not see rounds, and I had NOT read it before today.

- `names_probe.py <landing_homework.py>`: `_names_pr(7)` against 53 ways a person might write it, main vs merged. Main: missed 10 real namings, matched 12 non-names. Merged: **missed 5** (`PR number 7`, `PRs 7 and 9`, `pulls 7`, `PR (7)`, `Pull req 7`), **matched 4 non-names** (`PR 7-th`, `PR 7.5 ms`, `PR 7,000 rows`, `pull 7 more`). A miss is the quiet direction (the clerk's warning goes silent about a round); a false match is only a spare warning.
- How we really write it (8,109 letters): `#N` 19,567 uses, `PR N` 314, `pull request N` 9; the five missed forms: `PRs N` 15 uses, `PR (N)` 1, the others 0. In practice the quiet risk is tiny.
- `mutants.py` (needs the house's tests/conftest.py for a database per test; see the SETUP LESSON): nine parts of the pattern broken one at a time, the PR's 45 tests must go red: **8 of 9 caught**; M2 (`#7th` is accepted) survives, which only adds a spare warning.
- The PR's tests against MAIN's code: 8 fail, 37 pass (the body says 9 and "all 41 pass"; the file now has 45 tests, so those numbers are stale).
- SETUP LESSON (mine, not the PR's): my first scratch runs had NO per-test database, so one test's round leaked into the next and the control "failed". I proved my runs wrote only into databases inside my own scratch folders and that Aether's live ledger holds none of my test rows (read-only check). With the house's own conftest.py all 45 pass.
- The pattern locates which round names a PR to WARN; it never blocks.
