# The landing line — draft, 2026-10-10

**Dad's words, 2026-10-10:** *"no the whole point was to have it automated and running smoothly, instead we have a runaway pile of fixes that never land."* And, asked whether the machine may finish the merge once Aletheia has said yes: *"yes you can finish it on your own :)"*.

**What exists already (read, not guessed).** `divineos stamp-ready <pr>` stamps a draft PR with its External-Review body, marks it ready, and merges, with `--dry-run` that changes nothing and `--no-auto-merge`. `divineos audit pr-merge-check` verifies the guardrail trailer. `divineos pr-collisions` shows which PRs touch the same files. `scripts/merge_surface.py` measures hot files for merge order. `scripts/verify_push_landed.py` reads the server. What does not exist: a list of every waiting PR with its one next step, a runner that lands the ready ones in order and brings every workspace up to date, and a cap on me opening more branches while the dock is full.

**Measured today.** 33 open PRs, 32 of them drafts. 16 are `cloud/*` repro drafts opened by another helper, 7 are Aria's, the rest mine. The pile jumped mostly by those 16.

**Piece 1, the queue (`divineos landing`, read-only).** For each open PR run the existing judge, `stamp-ready --dry-run`, and sort by what it says: READY to land, WAITING (no round or no Aletheia confirm for this head), CHANGED (authored code differs from what she confirmed, goes back to her), BROKEN (checks red). One line each with the single next step. It does not re-implement the rungs; it asks the judge that already exists, so there is one definition of "ready".

**Piece 2, the runner (`divineos landing --land`).** Lands every READY PR via `stamp-ready` in an order from `pr-collisions` (PRs sharing hot files adjacent, stacked ones together), one at a time, reading the server back after each (`verify_push_landed` style) and stopping at the first failure. Afterwards updates each workspace from main. It never touches a PR the judge did not call READY.

**Piece 3, the cap.** A branch-count gate: if open PRs exceed a limit, a new `git push -u` of a NEW branch is refused with the line that says how to bring the count down. Counts against the live remote, never local refs (the 10-06 ledger's lesson).

**What this does not do.** It does not review anything and cannot tell a thin confirm from a real one. It carries confirmed work home; whether the work is good stays with Aletheia.

**Order of build.** Piece 1 first, tried on the real 33. Then piece 2, tried on one already-confirmed PR. Then piece 3.
