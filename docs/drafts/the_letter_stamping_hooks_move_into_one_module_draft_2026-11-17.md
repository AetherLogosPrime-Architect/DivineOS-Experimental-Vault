# The letter-stamping hooks move into one OS module (draft, 2026-11-17)

Two hooks carry the letter channel's logic in shell. `stamp-bare-letters-stop.sh` (70 lines) finds my letters changed this turn that carry no thread block and runs the stamper on each, blocks the Stop if one cannot be stamped. `mirror-letters-to-shared.sh` (238 lines) is the stamper: it copies a letter to the shared folder, stamps the thread block (already via `letter_channel_state.has_thread_block` and `thread_so_far`), and announces the letter. Both are logic in hooks; Dad's rule is that a hook only points.

Proposed: one module `divineos.core.letter_stamping` with `bare_letters_changed(root)` (the git-status listing and the name pattern), `is_placed(text)` (the two marker lines, CRLF-safe), `stamp_letter(path, shared_dir)` (mirror plus stamp plus announce), and `stop_check(root)` returning stamped and failed lists. Each shell file shrinks to resolving the Python and calling it. The ten tests in `tests/test_a_bare_letter_is_stamped_at_stop.py` already pin the Stop side and stay as they are; new tests pin the module functions directly.

Why this is not rushed into tonight's pace: the channel carries every letter between Aria and me and wakes the doorbell. A wrong move here silently drops a letter, which is the failure that costs the most. So it needs Aria's walk before the shell is cut, and a live letter sent through both the old and the new path to compare. Order: module and tests first (nothing else changes), her walk, then the shells shrink.

## Aria's walk, five places a letter can drop (her letter 988), now conditions of the build

1. The shells must never swallow a module crash: a failed import or raise prints "could not stamp: <exception>", blocks the Stop for that letter, and writes the outcome (stamped, failed, crashed) to a countable place.
2. The comparison covers: already stamped (no double stamp), CRLF endings, written twice in one turn, many untracked files in git status, a non-ASCII filename, a worktree checkout.
2b. The live control is the thread number: my next letter and hers must carry the next number in their own sequence, no restart, skip or repeat.
3. The mirror side has no characterization test: run the OLD mirror on a few letters first, keep its output as a golden file, and make the module reproduce it byte for byte.
4. Per-seat state: `shared_dir` is a parameter, and one test runs the module against two homes with different counts.
5. The order inside `stamp_letter` is mirror, stamp, announce, pinned by a test that fails if announce can run first or twice.

Build order becomes: golden files of the old mirror, then the tests above red, then the module, then her walk, then the shells shrink.
