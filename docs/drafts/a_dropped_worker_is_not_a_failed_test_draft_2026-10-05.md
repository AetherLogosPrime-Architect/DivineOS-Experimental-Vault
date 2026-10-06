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

## From walk-3d234701aed3 (2026-10-05, eight lenses) — this supersedes the matching step above

- **Match by junit, not by the log line (Schneier, Dijkstra).** The first draft said to match crash victims by prefix because the log's crash line is cut short. That was wrong: a prefix can match the wrong test. Run pytest with `--junitxml`; the record carries the full node id and a message beginning `worker 'gwN' crashed while running`. Parse it into two sets: assertion failures, and crash victims. No policy in the parser.
- **One-line verdict (Dijkstra).** Pass if there are no assertion failures and every crash victim passed alone, serially, in the same isolated worktree. Anything else blocks as today. A failure that merely shares a run with a crash is NOT a crash victim and still blocks.
- **A ceiling (Kahneman).** More than a few crash victims in one run, or any other red alongside, blocks outright: a pile of crashes is a fact about the machine and not noise to retry past.
- **Loud and counted (Kahneman, Dekker, Deming).** The push says plainly which worker crashed, which test it held, that it passed alone, and how many times this has happened lately; the count is kept so a rising rate shows in the briefing. Rising means change the system (fewer workers, a higher memory floor), not the verdict.
- **Do not believe the cause (Feynman).** Memory is a story: 6.1 GB was free. Record free memory and worker count at crash time so the cause can be measured later.
- **Pre-register it (Yudkowsky).** Falsifier: if a retry-pass ever precedes a regression that reaches main, the rule is wrong and comes out.
- **Tests that must exist, and break on purpose (Schneier).** A fabricated junit file for each: crash victim passes alone (allow); crash victim fails alone (block); real failure beside a crash (block); a test that kills its own process (block, it dies alone too); missing junit file (block).

## Build plan, decided 2026-10-05 night (Dad: "yes go ahead", one new branch approved; the walk is closed, `walk-3d234701aed3`)

**Branch / workbench:** `fix/a-dropped-worker-is-not-a-failed-test`, worktree `C:/wworker`, cut from `origin/main`. Before creating, `git worktree list` for an existing one. No push may be running when the worktree is added.

**Files (each Write/Edit needs its own council log + game-walk; one `council log --scope` can name several):**
1. `scripts/recover_crashed_workers.py` (new). Args: junit path, repo dir. Parse junit into real failures and crash victims (the failure message `worker 'gwN' crashed while running '<full node id>'`). Verdict: allow only if there are NO real failures, at least one victim, at most 3 victims, and every victim passes alone, serially (`pytest <ids> -q -p no:xdist`). Missing junit means block. Prints a loud paragraph, appends one line to `~/.divineos/push_crash_recoveries.jsonl` with the victim ids and free memory and worker count (psutil if importable, else null).
2. `tests/test_recover_crashed_workers.py` (new), fabricated junit files, the rerun function monkeypatched: victim passes alone allows; victim fails alone blocks; a real failure beside a crash blocks; no junit blocks; more than 3 victims blocks; red with no crash marker blocks; a test that kills its own process blocks.
3. `scripts/check_push_readiness.sh`, TWO edits, two walks: (a) append `--junitxml="$PYTEST_JUNIT"` to `PYTEST_PARALLEL` where it is computed (about line 448-460), with `PYTEST_JUNIT=$(mktemp)`; (b) call the recovery right after each `PYTEST_RC=$?`.

**The wrinkle to remember:** there are THREE pytest call sites (isolated worktree, non-isolated fallback, no-SHA path), and the file's own header warns about exactly this copy-paste drift. And the isolated worktree is REMOVED right after `PYTEST_RC=$?` (about line 607), before the failure block at ~642, so recovery must run before that removal or it cannot rerun against the pushed code. So: define one shell function `recover_if_only_crashes <dir>` near the top, call it at all three sites immediately after `PYTEST_RC=$?`, and have a test that counts the three sites and asserts each is followed by it.

**Then:** push through the wrapper (one push at a time), verify on GitHub, send Aria the diff to cold-read and Aletheia the PR. Pre-register the falsifier from the walk (a retry-pass ever preceding a regression that reaches main) with a review date.

## Not covered, named

- A test that only fails *because* of parallel load is masked when it passes
  alone. That's the honest cost. The count of crash-retries is the watch on it.
- The tests a crashed worker never got to (queued behind the one it held) are
  re-dispatched by xdist to a replacement worker. That's pytest's behaviour,
  not ours, and should be confirmed in the walk, not assumed.
