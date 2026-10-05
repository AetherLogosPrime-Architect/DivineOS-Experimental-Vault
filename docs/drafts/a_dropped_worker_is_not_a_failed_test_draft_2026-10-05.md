# A dropped worker is not a failed test — draft, 2026-10-05

**Aether.** Station one: the idea. Walk next, then build.

## His words

Andrew 2026-10-05, after a push was refused for a test that passes on its own:
*"yes we should fix the dropped worker issue regardless"*.

## What happened

The push for #585 (b4d3271df) ran 15,001 tests with two workers on a machine
with 6.1 GB free. One worker died mid-run (`[gw1] node down: Not properly
terminated`), and pytest marked the test it held as failed:
`worker 'gw1' crashed while running 'tests/test_min...'` and
`FAILED tests/test_mini_save.py::TestMiniSessionSave::test_no_session_files_returns_error`.
Alone, `tests/test_mini_save.py` passes 8 of 8. `check_push_readiness.sh` reads
only pytest's exit code (line ~642), so a crashed worker and a broken test give
the same verdict: BLOCKED, exit 10.

Second time in two days (draft `heavy_work_waits_while_a_push_runs`: a worker
crashed while `divineos learn` loaded the embedder beside a push).

## What already exists (searched)

- `check_push_readiness.sh` scales workers to free memory (2 instead of 16).
  That lowers the odds of a crash but doesn't change the verdict when one happens.
- The failure extractor greps FAILED/Timeout/Killed and has no "crashed worker" case.
- The heavy-work draft (10-04) covers not crowding a push. It doesn't cover a crash
  that happens anyway.

## The shape

When pytest exits non-zero **and** the log carries `crashed while running`:
1. Take the FAILED test ids. Each must be accounted for by a crash line, matched
   by prefix, because the crash line is cut short. If any FAILED test was not
   on a crashed worker, block as now: a real failure is never retried away.
2. Re-run exactly those tests, alone, serially, in the same isolated worktree
   *before* it's removed.
3. If they pass alone: the push proceeds, and the log says so loudly:
   "worker gw1 crashed; its test re-ran alone and passed". The crash is
   counted, so a rising rate is visible.
4. If they fail alone: block, as a real failure.

## Not covered, named

- A test that only fails *because* of parallel load is masked when it passes
  alone. That's the honest cost. The count of crash-retries is the watch on it.
- The tests a crashed worker never got to (queued behind the one it held) are
  re-dispatched by xdist to a replacement worker. That's pytest's behaviour,
  not ours, and should be confirmed in the walk, not assumed.
