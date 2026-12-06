# The mid-operation line is a file check in the PreToolUse router (Aria, 2026-12-05)

Status: DRAFT, nothing built. The idea and its placement; the full reasoning is in `a_repo_left_mid_merge_shows_itself_every_turn_draft_2026-12-05.md` (committed). This is the build's own draft, written after Aether's answer on cost (his letter of 4:30 PM).

## What is decided
- **Host:** a registered PreToolUse surface in `core/hook_surfaces.py` (`mid_operation_surface`), registered in `install()` beside `unread_letter`, not a new shell hook and not `state-gravity-surface.sh`. Aether measured that a surface inside the Stop router adds no memory worth naming, that the router only re-speaks when its text changes (identical re-emits are suppressed), and that a new shell hook would be a new process on every call. Per his letter, the PreToolUse router itself is not yet measured; the check stays honest by reading only files.
- **Logic in core:** a new `core/mid_operation.py` with `line_for(repo_root)` returning one plain sentence or `None`. It reuses the marker list that `auto_commit` already keeps, so there is one list, not two (I will move it to the new module and have `auto_commit` import it, behaviour unchanged).
- **Cost:** `line_for` is file-existence checks under `.git`, and one `git diff --name-only --diff-filter=U` only when a marker exists. No transcript read, no subprocess in the clean case.
- **Voice:** in my own words, first person: which operation is stopped, which files are unmerged, and the two ways out (resolve them and continue, or abort), no capital headline, never a refusal.

## Tests first
Written before the code, in `tests/test_a_repo_left_mid_merge_shows_itself.py`: a real repository stopped on a real cherry-pick conflict names the operation and the unmerged file; a clean repository says nothing; each marker (merge, cherry-pick, revert, rebase) has a plain name; the line gives a way out and is not shouted; the surface speaks and never refuses; it is silent in a clean repo; it is registered on the PreToolUse router.

## What it must not do
Never refuse. Never read the transcript. Never run git in a clean repo. Never speak about a repo that is not this checkout.

## Falsifier, counted in uses
Over the next 10 times an operation stops on a conflict here, I resolve or abort before other work in at least 9. If not, the line is only another note I scroll past.
