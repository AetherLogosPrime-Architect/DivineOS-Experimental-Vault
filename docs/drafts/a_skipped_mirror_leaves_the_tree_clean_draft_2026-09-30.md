# A skipped mirror leaves the tree clean

**Status:** draft, station 1 (Aria's objection already in; see below). Not built.
**Date:** 2026-09-30, night
**Replaces:** PR #547, which closes with a pointer here once this lands.
**Prior art searched:** docs/drafts for regenerated mirror / restore HEAD / dirty tree. Nothing.

## Measured

PR #547's 8 tests run against main at e481bdd30. Once main has the `origin/HEAD` its skip needs, it passes 5 of 8. Main already keeps regenerated archives (`docs/archives/*`) off code branches, which was #547's whole reason.

The 3 that fail are main's design choice, plus one real bug:
- design: main says mirrors belong to main and rebuild from the DBs, so they are never retargeted to the substrate branch. Aria and I agree this is right: a second home is the copy that drifts.
- **bug:** `auto_commit` skips the mirror and leaves it **modified on disk**, so every checkpoint on a non-main branch leaves the same files dirty, forever (`M docs/archives/claims.md`).

## Shape

On a non-main branch, after skipping a regenerated mirror, restore it to HEAD. It rebuilds from the DB, so the restore loses nothing.

## Aria's guard (station 3, 2026-09-30), required

"Restore to HEAD" is an overwrite. On a mirror that's free. On a letter it destroys the only copy. So the restorable set must be pinned to exactly `docs/archives/`, and proven to overlap no authored prefix (letters, dreams, exploration, family). #547's two tests that pin this move here with the restore. They do not close with the PR.

## Council walk-d8f579d59dec (8 lenses), what changed

- **The core exception (Penrose, Yudkowsky, Dawkins, converging):** "pure function of the DB" is false on a branch that changes the archive GENERATOR. There, the dirty archive is that PR's own correct output, the evidence it works. **Skip the restore when the branch's diff against main touches the generator or `docs/archives/` itself, and say so.** Otherwise the restore hides a broken generator and kills the PR's evidence.
- **Knuth:** the restore gets its own restorable set, asserted at import to be a subset of the mirror prefixes and disjoint from every authored prefix. Widening the skip list must never silently widen the overwrite. Aria's guard, made structural.
- **Schneier:** compare resolved, case-folded, normalised paths. Refuse symlinks and anything resolving outside `docs/archives/`. Fail closed: when in doubt, leave it dirty.
- **Jacobs:** restore only the paths this same call classified from this tree's own status. Never sweep the folder.
- **Beer:** the restore is logged in the same warning line, never silent.
- **Dillahunty, a precondition before any code:** prove once that regeneration is reproducible. Delete an archive in a scratch checkout, regenerate, diff. Until then, "loses nothing" is a belief.

**Dillahunty's precondition: MET, 2026-09-30.** Ran `archive_export.export_all` twice into a fresh scratch folder. All 11 files are identical between runs, once the `Exported:` timestamp line is excluded. Against the committed copies they differ only by DB growth, e.g. principles 1130 lines, claims 566. So a restore to HEAD is recovered by the next export. Two side findings: (1) the exports are WINDOWS, not full mirrors (claims and observations capped at 100, decisions at 50), so the archive was never the only copy of anything; (2) `divineos archive-export` is defined in cli/event_commands.py but is not a reachable command ("No such command"). That's a separate bug and needs its own fix.

**Walk quality, recorded as measured:** finding distinctness mean 0.433, max 0.582 (Penrose/Yudkowsky). Reference: real walks run 0.21–0.27, and nine restatements score 0.44. Part of that is real convergence on one exception, and part is likely one voice writing eight lenses. Aria's station 4 should treat the walk as thinner than it looks.

## Falsifiers (N-events)

- After any checkpoint on a non-main branch, `git status --short docs/archives/` is empty.
- Any authored file restored or modified by this path, ever, even once. This is the one that matters.
- Mirror bytes on main still update from the DB at main's own checkpoint.

## Order

Draft, then his-words (none expected: mechanical), then the council walk, prereg, tests (the two moved guards plus a dirty-tree test failing on main), build, Aria's station 4, Aletheia. Then close #547, and remove its branch with Dad's yes.
