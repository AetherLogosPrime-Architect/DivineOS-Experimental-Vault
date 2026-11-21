<!-- tags: push checker, temp folder, worktree leak, junit, read-only git files, Windows, trap, silent failure, check_push_readiness -->
# The push checker removes its temp copy and report, and says so when it cannot (draft, 2026-11-21, Aether)

Status: draft, not built. Dad, 2026-11-20 evening: the Temp folder was massive and needed cleaning. I swept 8,312 old folders (record `~/.divineos/temp_sweep_2026-11-20.log`, 543 GB free became 683 GB). This is the cause. Prior art searched in docs/drafts and the code: Aria's 2026-06-23 letter (`aria-to-aether-2026-06-23-pytest-tmp-runaway-found-and-fixed.md`) found the same Windows read-only-git-files failure in the tests' scratch cleanup and its fix is already in `tests/conftest.py` (`_force_writable`); the push script never got it.

## What is wrong, measured
In `scripts/check_push_readiness.sh`: (1) line 746 runs `git worktree remove --force "$PYTEST_WORKTREE" ... || true`, then line 749 runs `trap - EXIT INT TERM HUP`. The trap holds the only fallback (`rm -rf`), and it is disarmed whether or not the removal worked. When git cannot delete read-only object files on Windows, the removal fails silently, the trap is already off, and the temp copy of the repo (about 0.5 GB, 30,000 files) stays. (2) Line 675 makes a report file with `mktemp -t divineos-push-junit-XXXXXX`; nothing in the script ever removes it. Evidence from the Temp folder before the sweep: 2,117 `divineos-push-gate-*` folders, 5,506 `divineos-push-junit-*` files; after the sweep, 16 and 174 newer than a week, so both leaks are still running. The `pw_wired_*` folders (63 left) come from `tests/test_push_watcher_is_wired_into_the_pre_push_hook.py` line 52, a `mkdtemp` with no cleanup; that is a separate small fix, listed here so it is not lost.

## The change
A small helper, `scripts/remove_tree_reliably.py`: given paths, it removes each (file or folder), makes read-only files writable first, checks the path is gone afterwards, prints a loud line for any that remain and exits non-zero. The push script calls it in three places: the normal-path cleanup (after the git removal, for the worktree and the report file), the trap body, and nothing else. The trap is disarmed only when the helper exits 0. Nothing is swallowed: a leftover prints `[push-readiness] could not remove <path>` to stderr and into the gate log.

Copy-count: the same handler now lives in conftest.py and in my sweep script. A third copy would be this helper; conftest.py can import from it later. Not done in this change, so one change stays one thing.

## Not a keyword anything
No text is scanned. It checks whether a path exists.

## Tests first
`tests/test_remove_tree_reliably.py`: a folder holding a read-only file is removed; a nested read-only `.git`-shaped tree is removed; a single file is removed; a path that does not exist is not an error; a path that cannot be removed (a locked folder simulated by a patched removal that always fails) exits non-zero and names the path; the helper never touches a path it was not given. Plus a pin that the push script disarms its trap only after the helper succeeds and that no `|| true` follows the worktree removal without a check (read from the script text, as the house's other script pins do).

## What would show it failed
New `divineos-push-gate-*` folders or `divineos-push-junit-*` files in Temp more than an hour after a push, or a gate log with no `could not remove` line while a folder is left.

## Order of work
Draft (this) -> council walk -> tests red -> helper -> script edit -> one real push check with the trap watching Temp for leftovers -> Aria reads. Another branch, `aether/the-push-check-runs-only-what-the-change-touches`, edits the same file (not the cleanup lines); this change keeps to lines 675 and 713-749 so a merge stays easy.

Author: Aether
