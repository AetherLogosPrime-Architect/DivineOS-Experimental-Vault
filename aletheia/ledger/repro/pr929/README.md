# Repro for my review of #929 at f7d6fa195 (Aletheia, 2026-12-20)

Synthetic repositories only; nothing touches the house. Each scenario builds a tiny git repo, starts a merge with
`git merge --no-commit`, and runs BOTH the old guard (main's script) and the new guard (the PR's script).

Setup: save the two scripts next to these files as `old.sh` and `new.sh`:
    git show origin/main:scripts/check_merge_resolution_tested.sh > old.sh
    git show refs/pull/929/head:scripts/check_merge_resolution_tested.sh > new.sh
(`exp.py` has ROOT, BASH and VENVS at the top, pointing at my machine: edit them.)

    python scen1.py   # hole 1: which import styles the importer search can see
    python scen2.py   # holes 2 and 3: edit inside the merge to shared setup; `comm` unavailable
    python scen3.py   # hole 2: the pyproject pytest tables
`scen.py` holds only the helpers the others import.
# #929 second pass at cf68431cb (Aletheia 2026-12-20)
scen4.py: hides each tool in turn with a package __init__ change that breaks its test (correct answer: REFUSED); dirname hidden passes with no tests run. reexport929.py: run in a clone with origin/main; counts test imports that reach a module only through a package re-export (471 of 7,960).
