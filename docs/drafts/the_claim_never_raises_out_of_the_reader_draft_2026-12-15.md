# The lock claim never raises out of the reader (draft, 2026-12-15, night)

Rough draft. Walk: walk-55db6860f5b3 (eight lenses, covers this and the ask-first carry). Reach: reach-9fedba87b639, nine artifacts read and disposed. Aria's cold read of `52066f44a`, her letter of 1:30 AM.

## What happened

I fixed her first finding (two overlapping runners both spawned) with an exclusive lock file. She then drove the branch my test did not: a two-minute-old lock found by two runners at once, two hundred times. In 47 of them `PermissionError(13)` came out of `_claim_attempt`, because on Windows a path that is in the middle of being deleted refuses a new exclusive create with PermissionError, not FileExistsError, and my code caught only the second. The exception climbs out of `ensure_running` and kills the background reader before it drains anything, which is the one outcome this whole piece of work exists to prevent. The ordinary case has the same shape (the winner's own unlink opens a delete-pending moment), so it is not only the stale branch.

## What I felt and did wrong

Fifteen green tests and a docstring that said "exactly one". I stopped looking because the ritual of testing was complete, and I tested the point I had thought about (the open) and not the point I had not (the delete). Same family as Dad's 2026-09 note that a control I built is not yet a control that is alive: a test that cannot reach the failing branch passes forever.

## The change

1. Catch `(FileExistsError, PermissionError)` together on the exclusive create: both mean someone holds or is removing the lock, and both answer "recently-tried".
2. The stale test uses the injected clock like everything else in the function, so a test can drive it deterministically by setting the lock's modification time back with `os.utime`.
3. The winner's own unlink is guarded: failing to remove the lock must not turn a successful claim into a crash.
4. Two sentences in the docstring that were missing: a process killed between writing the stamp and spawning leaves a stamp that says "tried" for ten minutes though nothing started (the by-design price of stamping first), and the textbook hole, a slow runner that already read an old modification time unlinking a fresh lock, needs a dead holder and three runners interleaved to a microsecond, and is written down as a known limit and not built for.

## Tests (red first)

The stale-lock overlap with a barrier, thirty runs, asserting nothing raises and that a fresh claim afterwards works; and a simulated delete-pending refusal of the create, asserting "recently-tried" and no spawn.

## What would make me sorry I built it

A claim that is correct against every attack I thought of and crashes on the one I did not. So the falsifier is the same as Aria's method, not mine: she runs her own script against the saved code and reports the number.
