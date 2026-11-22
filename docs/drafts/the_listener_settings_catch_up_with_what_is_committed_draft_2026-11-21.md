# The listener's settings catch up with what is committed (draft, 2026-11-21, Aether)

**Status: DRAFT, small. Nothing built beyond what is stated below.**

## What went wrong, and how I know

Commit `37fc78c55` (PR 852 merged into my live branch, switched off) says in its message that the `map` lane was decided plain and written into `.claude/own_words_link.json`. The file in that commit does not have the decision. My first commit attempt was refused by the build-flow door before the command ran, which skipped the `git add` for that file in the same command; my second attempt staged only the new test. The tests had passed on my working copy, not on what I committed: at that commit, the PR's own build-time test (every retriever lane has a decided clear) would fail, because the retriever has gained a `map` lane since the PR was written. Found by reading `git status` after the next commit and seeing the file still modified. Passing in the working tree and passing in the commit are two different claims.

## The change (two lines in one file)

1. `map`: `shown_plain`, with the reason written in (a map card has no author and no file to open, is shown in full, capped at one per answer; same reasoning as `moment`). Already made in the working copy, committed here for the first time.
2. `worklist`: from `undefined_placeholder` to `show_command` with `divineos show {hit_id}`, because Aria's `9049c9ab1` (show opens worklist rows) is now carried (`b6be92ca0`). The placeholder note said exactly this would happen.

## What is checked

The listener tests, her carried commit's tests, the new off-pin and the author-frame cases: 72 pass in the working tree with both lines present. To make the claim about the COMMIT and not the working copy, the check is repeated from a clean checkout of the new commit (a throwaway worktree), not trusted from the tree.

## Prior art found

`show_opens_worklist_rows_draft_2026-11-08.md` (Aria's, the reason for the second line) and `fold_the_reflection_room_and_own_words_hooks_into_the_router_draft_2026-11-17.md` (a plan to fold the listener's hooks into the router; it does not touch this settings file).

## Owed, not done

The search the listener is meant to run is still not built (the hook says so itself); the reader that makes a logged hit visible; one real run through the real registration; a timing of a cold run against the ten-second hook timeout.
