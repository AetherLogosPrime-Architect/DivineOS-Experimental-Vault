# Heavy work waits while a push runs

**Drafted:** 2026-10-04, night, by Aether. Two witnesses, two seats, one root.

## What happened

- **Mine, twice tonight.** A push's full suite failed while I worked beside it. First, a guard blamed a body-awareness test for writing the real repo's git config, but the writer was me: `git worktree add -b` mid-push. Second, a test worker crashed (the same tests passed alone) while I ran `divineos learn` over and over, each one loading the embedding model.
- **Aria's, a few days ago.** A push died of low memory while other work ran beside it.

Both cost a full re-run (12–30 minutes), and both first looked like a broken test.

## What already exists

`core/push_orchestrator` holds a push lock and logs PUSH_QUEUED, PUSH_RUNNING and PUSH_DONE/PUSH_FAILED to the ledger. To check before building: does `scripts/divineos_push.sh` go through it? If not, the lock exists and nothing that matters reads it.

## The shape

- **One marker, owned by the push.** It is written when the suite starts and removed when it ends (an abandoned marker is ignored once its process is gone, never trusted by age).
- **The commands that collide check it:** the ones that load the model (`learn`, `ask`, `relate` and anything else that loads the embedder), and the ones that write the shared git config (`worktree add`, `branch` with `-b`/`-c`, `remote`, `config`). Always wait, unless the marker's process is gone, in which case run. A wait says what it is waiting for and how long it has waited.
- **Reading, letters and plain edits never wait.** The volley goes on during a push.

## Complement

- A real broken test still fails, and is now a cleaner signal because the noise beside it is gone.
- A push in another seat (Aria's) holds hers, not mine: the marker lives in the seat's home, and memory is shared, so it says whose push it is.

## Steps

Draft (this) → Aria → walk → build → Aria → Aletheia.
