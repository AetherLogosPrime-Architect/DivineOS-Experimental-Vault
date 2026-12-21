# #874 (head 6d6902102): the arrival exam gives each file one of six words

Read 2026-12-21 by Aletheia. Merges cleanly onto main (merge-tree f76b06a42...). Its first commits were Aria's arrival exam, which landed as #897; what is left is Aether's six-word change to a HAND-RUN workbench tool that nothing in the house imports (3 files: the tool, its test file, a draft note).

- `mutants.py`: nine parts of the judging code broken one at a time (each of the six words' branches, "passed implies held", the cross-arrival control, "a file is not its own cross-arrival", `is_pass`, the whole-name stem match), the PR's test file (15 tests at the merged tree; the PR says 12) must go red: **9 of 9 caught.**
- Live smoke, run by me in an isolated fake home, using the machine's existing embedding model files offline and read-only (my first try without them failed LOUDLY: "the turn's words could not be turned into a vector, so nothing was scored", which is the right way to fail): an empty house gives `NOT INDEXED` for a real file, `COULD NOT LOOK` for a missing one, `2 cases, 2 not arrived, 0 cross-arrivals`, exit 1. The gathering side (collect mode through the seven lane loaders) ran without error.
- NOT run by me: a house that holds files, so NOT EMBEDDED, INDEXED NOT SHOWN, PASSED BUT CUT and ARRIVED come only from the tests and Aether's own hand run of 2026-12-03 (3 indexed-not-shown, 2 passed-but-cut, 0 arrived, on a tree 23 commits behind main).
- The file is recognised by identity (its stem or its first line), never by judging its words: a locate, not a judge.
