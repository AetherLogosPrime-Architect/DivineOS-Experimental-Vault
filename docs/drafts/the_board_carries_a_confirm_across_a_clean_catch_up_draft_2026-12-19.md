# The board carries her confirm across a clean catch-up

**Written:** 2026-12-19, about 10:35 AM Pacific. **Branch:** `aria/the-board-carries-a-confirm-across-a-clean-catch-up`. **Status:** built and tested on my seat, not pushed, not merged.

## Why this exists

Dad, 2026-12-19: making every waiting fix be up to date was a treadmill. A merge of main into a branch changes its head, and the landing board compared only the commit hash, so a fix whose own change had not moved at all read CHANGED and told us to ask Aletheia again. The merge gate has had the right rung since June (`validate_external_ai_confirm`: same patch-id after a catch-up is the same reviewed change). The board never asked it. Aether found the split the same morning: two instruments, one fact, and the one the family reads had no memory of the rung.

## What it does

`classify` takes an optional `carried` callable. A confirm at an older head counts as at the live head when `same_change` says the branch's own change is the same: the patch-id of the old head and of the live head, both over merge-base with main, through the existing `compute_branch_patch_id` (imported lazily so core does not load the command layer). `git_carrier` is the real one: it fetches main once on first use, fetches a live head the board does not hold, and resolves her short sha to a full commit. `divineos landing` and the briefing row both hand it to `classify_pile`, so it fires on its own with no one remembering to ask.

Every way of not being able to tell reads CHANGED: an old head that does not resolve, a prefix too short or ambiguous, a patch-id that cannot be computed. A carried confirm also yields to any hold of hers unless it is provably newer than the hold, and a failed fetch is said on the row so a stale clone is not mistaken for a changed fix.

## What it does not do

It is a signal, not a proof. The same patch-id is the same reviewed change, not the same behaviour once merged; this morning's type-checker failure (untouched lines broke on every request at once) is the proof that disjoint is not independent. READY from this path still goes through `stamp-ready` and the rerun of the checks, which stay the judge. A hold at an older head she placed earlier than the confirm does not stop a carry; one that is newer, the same day, or undated does.

## Evidence

- Tests first, in a real temporary git repository: a clean catch-up carries; an edit after she looked does not; a conflict resolved by hand does not; an old head that is not in the repository does not; a too-short prefix does not. 80 tests pass across the new file, the briefing row, and the neighbouring landing tests.
- On the real pile of 57 open requests: one row moved (#820, CHANGED to CONFIRMED) and the other CHANGED row stayed CHANGED.
- Two walks (nine lenses each). The first found the briefing row asked the old question and would have disagreed with the board; patched with a test that failed first. The second, after Aether's cold read, found a start-stall in the fetch limit; patched.

## Seen by

Aether read both source diffs cold (not the tests, nothing run) and named four limits: a hold at an older head, a silent failed fetch, carry by any confirm, and that it must run in both windows. The first two are patched; the third is covered by the first; the fourth is his to run on his seat and until he has read a row move there this is written and run on one seat, not working in both.

## The half that was withdrawn

I also built a change to the merge gate that stopped refusing a PR merely for being behind main when no files overlapped. Aether's argument against it, the type-checker morning, is right and I withdrew it. It stays a local branch with that reason. The better design, requiring the checks to have run on a merge ref that contains current main, is Aletheia's question to loosen or not, because the October rule is hers.
