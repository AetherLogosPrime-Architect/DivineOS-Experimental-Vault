# One letter-passages rebuild at a time (draft, 2026-12-09)

Status: OPEN. Small. Found at the end of today's auto-cycle: the sleep phase `memory_link_refill` failed with "table passages already exists" and the next step, `linkage_warm`, with a PermissionError, three seconds apart.

## Searched first
`docs/drafts` searched for the passages index and concurrent rebuilds: the memory-link drafts mention the index and its atomic swap, none a lock between two builders. `letter_passages.build` writes `.new` copies beside the final files and swaps them in with `os.replace` ("an interrupted build leaves the old index whole"); nothing stops two builds from running at once.

## What I read
The index lives per seat (`~/.divineos-aria/data`), no leftover temp or journal files now, so the two failures were a transient collision: two builders in one seat at the same moment (the sleep phase and the warm step, or a background warm), both writing the same `.new` files. The first got "table already exists" on the other's half-made file, the second lost the final swap to a handle still open. Same cause, two faces.

## The fix
`build()` takes a per-seat lock before it writes anything: an exclusive lock file created with the process id. A second build that finds a live lock does not fail and does not run; it returns `skipped: another build is running` so the caller can SAY so. A lock left by a process that is gone is reclaimed (checked by pid and by age). The lock is released in a `finally`, so a failed build never strands it.

## What it must not do
Hide a skipped build as a successful one: the skip is a named result, never a zero. Block the compose hook (builds are offline already). Leave a stranded lock that makes every later build skip forever: age and pid reclaim it.

## Slots
1. A lock file left by a crash. Closed by the pid check and a maximum age.
2. A skip counted as a success by the caller. The result carries a `skipped` key and the sleep phase prints it.
3. Two seats sharing one folder: the lock file is in the same folder as the files it protects, so it protects whatever shares them.
