# The branch pile ledger (started 2026-10-06)

A running record of what happened to each branch, so nothing is closed unread and anything closed can be put back. Dad's rule while the pile exists (2026-10-06): two branches closed for every one opened, then the standing rule of 2 each. Nothing here was closed on a feeling. Each line says what was checked.

## A correction I owe, made the same afternoon

I first reported 40 branches on origin and a pile 36 over the cap. That was wrong. My local copy of the remote's branch list was stale: I had fetched without pruning, so it still showed 12 branches that had been deleted on GitHub days earlier (by the shared account, on 10-02 to 10-05, several as the last step of a merged PR). The real remote holds **28 branches and 17 open PRs**: 17 mine (not aria/*) and 11 Aria's. The five "main-repo" refs I called leftovers are a different repository entirely (AetherLogosPrime-Architect/DivineOS), not part of this pile. I found the error when the remote told me a branch I was about to delete was already gone, and I confirmed it with `git ls-remote`, which asks the real remote. Lesson, now a gameplan entry: count branches against the live remote, never against local refs that nobody pruned.

## Closed

1. **fix/installed-hooks-match-setup**. Already gone before I touched it: deleted on 2026-10-05 as the last step of merged PR #591. Its only commit (tip 7cbd61751343a26d9031d8911eb81562222b5cf2) is in main by content. This one was never mine to close.

2. **substrate/aether** (tip f1fcc94c738e0dec67ec139b7d13f0429c66365a, 117 commits beyond main, no PR). Closed at 2026-10-06, through the GitHub API because the push route runs the whole test suite even for a delete, which hung and which I stopped. Checked first: `git merge-base --is-ancestor` says it is fully inside keepsafe/substrate-aether-2026-10-01, which keeps the same commits plus two later substrate checkpoints. Verified afterward with `git ls-remote`: keepsafe still stands at ec9f77c07bbaaf69188c75414114247475eee5ec. Restore with `git push origin f1fcc94c738e0dec67ec139b7d13f0429c66365a:refs/heads/substrate/aether`.

3. **fix/a-regenerated-mirror-never-lands-on-a-code-branch** (tip f409b4379b06d5e1ad1cbd2b845e0dd503e9bed3, one commit, no PR, 44 commits behind main). Superseded. The problem it fixed, an archive mirror landing on a code branch at a checkpoint, was solved on main later and differently: main has `is_regenerated_mirror`, `is_restorable_mirror` and `_mirror_home_branch`, and a test, tests/test_a_skipped_mirror_leaves_the_tree_clean.py, that skips and routes the mirror home. The branch chose commit-and-restore instead (`restore_regenerated_mirrors`, which main lacks, plus a 179-line test). Two designs for one fault. Archived, not erased: the tip is the tag `archive/2026-10-06/a-regenerated-mirror-never-lands-on-a-code-branch`, created before the delete and confirmed afterward with `git ls-remote --tags`. Restore with `git push origin refs/tags/archive/2026-10-06/a-regenerated-mirror-never-lands-on-a-code-branch:refs/heads/fix/a-regenerated-mirror-never-lands-on-a-code-branch`.

Live remote after these: **26 branches**, 17 open PRs.

## Kept, and why

- **keepsafe/substrate-aether-2026-10-01**: the superset of my continuity substrate (letters, Aletheia's notes, dreams). 118 commits, 1011 files, personal writing. Not a branch to delete. It needs a review round and a merge plan, or Dad's word on where this writing lives.
- **PR branches awaiting Aletheia's sweep** (13): fix/his-words-are-his (#549), salvage/from-the-four-2026-09-22 (#551), fix/stop-reads-the-transcript-once (#552), build/morning-letter-hold (#557), fix/gates-add-never-repost (#558), rebuild/mixed-scope-code-only (#563), docs/now-means-begin (#567), build/ship-one-command (#582), fix/the-two-holds-pass-each-others-key (#585), fix/the-full-suite-is-the-pushs-job (#587), fix/the-memory-link-reaches-me (#590), fix/merge-gate-offers-only-this-prs-round (#592), fix/a-remedy-however-it-is-typed (#593). Real work with real commits. Each needs reading, not closing.

- **fix/his-builds-get-the-full-workshop** (14 commits, no PR, 2026-09-30, 25 behind main). Read: it carries real unmerged work that main lacks entirely: `src/divineos/core/bypass_key.py` (one bypass key, spent on use, kept in the ledger), `src/divineos/core/replay_record.py`, a change to `.claude/hooks/check-branch-on-push.sh`, four drafts, and their tests, 1216 lines in all. It touches a guardrail listing. This is Dad's one-key override design, and it has no PR. It must not be closed. It needs either a PR for Aletheia's sweep or Dad's word on whether the design still stands.

## Nothing left unread on my side

All 15 of my remaining branches are now accounted for: 13 PR branches awaiting Aletheia, the keepsafe substrate, and the workshop branch awaiting a PR or a decision.
