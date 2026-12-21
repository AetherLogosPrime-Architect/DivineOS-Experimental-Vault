# #887 (head 52612ea9b): the hand-run door knows a folder that is not the house

Read 2026-12-21 by Aletheia. Merges cleanly onto main 6846c20a5 (merge-tree `a4ae6b14`); main has moved a lot in this file since the PR's base (499 vs 358 lines), so everything below ran on the MERGED tree, not the PR's old base.

- `door_probe.py <src folder>` : 16 command lines against `decide()`, once on main and once on the merged tree. Merged: the two harmless runs in an unrelated folder (A, B) are allowed (the fix); every route to the house's suite stays refused: absolute path, relative path, chained cds, junction named innocently, missing folder, unfollowable cd, bare run in the house's own subfolder. Main refuses A and B (the bug).
- `mutants.py` : six guards broken one at a time in a copy of the merged door; the PR's own 9 new tests must go red. **Four caught, two SURVIVED:**
  - M1 the "inside the house" check removed: all 9 pass; the probe shows `cd house/src && python -m pytest -q` (a bare run) would then be ALLOWED.
  - M6 `here is None or here in roots` loses its `here is None` half: all 9 pass; the probe shows `cd $SOMEWHERE && python -m pytest -q` would then be ALLOWED.
  Both are bare runs (no test file named); the PR's tests only try bare runs in an UNRELATED folder and named-path runs elsewhere.
- Pre-existing, not this PR: row N, a relative path to a CLONE's tests from an unrelated folder, is allowed on main too.
