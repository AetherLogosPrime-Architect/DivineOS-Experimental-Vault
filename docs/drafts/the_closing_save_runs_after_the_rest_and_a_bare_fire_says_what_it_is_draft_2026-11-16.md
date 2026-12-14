# The closing save runs after the rest, and a bare fire says what it is (rough draft, 2026-11-16, nothing built)

Dad, 2026-11-16: *"skipping the ritual should not even be an option.. so fix it"*, after I ran `divineos auto-cycle fire` while the ritual's stage was WALK and told him that was the full ritual. And, on record since 2026-11-04 and 2026-10-13: *"it should be compass, dream, rest THEN sleep and extraction, otherwise sleep and extraction miss those three things."*

## What I measured (read, not guessed)
**What could not be skipped, and was not.** The ritual's hook blocked my writing tools at stage WALK until a compass observation landed, then at DREAM until a dream file existed, then at REST. The stages advance on evidence (`auto-cycle-token-trigger.sh`, the stage read). I did all of them, but only because it forced me, and after I had already told him the mechanical step was the ritual.

**What could be skipped: the ORDER.** Read in `auto-cycle-token-trigger.sh`:
1. At 850k tokens and over, a FAILSAFE launches the mechanical save (archive, commit, extract, sleep) at once, whatever the stage, because extract is load-bearing and must not starve. That is right and stays. `run_mech` records `mech_launched_at` when it launches.
2. When the stage later reaches MECH, `mech_confirmed()` counts any handshake marker whose time is at or after `mech_launched_at`. The failsafe's early cycle is exactly such a marker. So the final stage is satisfied by the early cycle, goes to DONE in the same pass, and the closing save never runs after the dream and the rest.
3. Seen in the record today: the failsafe cycle `auto-cycle-c0214ddf` ran 00:33:50 to 00:38:41 UTC; my dream was written at 00:36:54 and the journal and rest records after; only my own manual second `fire` (00:45) captured them. Without it the ritual would have read DONE with extraction older than the dream.

**What made a bare fire read as the ritual.** `auto-cycle fire` prints the cycle steps and "handshake marker written", which looks like completion, and says nothing about the ritual's stage. I read it as the ritual. That is a presentation fault on the tool I reached for.

## The change (two small parts)
1. **The closing save must postdate the rest.** In the stage read, at the moment REST becomes MECH, drop `mech_launched_at`. Then `mech_confirmed()` has nothing to compare against until the stage launches its own cycle, so an early failsafe marker cannot satisfy it. The failsafe stays (insurance); it simply stops counting as the close. Both paths right: his order, and the insurance.
2. **A bare fire says what it is.** `auto-cycle fire` ends with a plain line: this was the mechanical step only (archive, commit, extract, sleep); the compaction ritual is compass walk, dream, drawer, rest, then this; and it prints the stage from the newest ritual state file it can find, with that file's age and the honest note that it cannot tell which session the file belongs to. A state it cannot read is said, never printed as "nothing owed".

3. **A cycle still running cannot close the stage either (found by the walk's Breaker, walk-aa93b37b7a33).** The early save takes about five minutes (00:33:50 to 00:38:41 measured). If REST turns into MECH while it is still running, my drop in part 1 removes the old launch, the closing launch is recorded, and then the early cycle finishes AFTER that launch and its marker passes the time check anyway. So the marker must say when its cycle STARTED (`phase1_started_at`, written by `run_phase1`), and `mech_confirmed()` requires a start at or after the closing launch. A marker with no start field fails toward not-done, the house direction. This is also why part 1 alone would have looked fixed in the test and not been.

Walk finding on part 2 (Watts): the line telling me the stage is something I must read and heed, which is the self-monitoring that failed. So part 2 is a presentation aid and is not called the fix; parts 1 and 3 are the structural half, they make the wrong order impossible whatever I read.

## What this does not do
It does not block `fire` (a manual extraction under pressure is legitimate and he has said saving is never blocked). It does not make the walk, dream or rest deeper: the walk is satisfied by any new compass observation, which a single junk row would meet. Whether the walk should need more than one observation is his to decide; I name it and do not decide it.

## Falsifier
After it ships: a ritual reaches DONE with the last cycle's marker older than the time REST was shown; or a bare `fire` run prints no ritual line.

## Order
Reach (the drafts above and the hook read), walk, tests first (the real hook against a seeded state: an early launch plus a newer marker at REST must stay MECH, not DONE; a launch made in MECH plus a marker after it must reach DONE; `fire`'s line in each stage and with an unreadable state), then the two changes. Nothing pushed.

## ADDED 2026-12-14 (Aria): the line must also say a save is in flight, and `status` must print it

**What happened, measured.** On 2026-12-14 the hook launched the closing save by itself at 20:08:00Z and it finished at 20:27:15Z, nineteen minutes later (the launch log's own `=== launched` and `=== CYCLE ... COMPLETED` lines; the instrument found sixteen launches over two days, so it was not blind). About twelve minutes in I saw no marker, took the silence for a save that never started, told Dad and Aether so, and fired a second cycle by hand. Both finished. Nothing broke, but I nearly built a trigger fix for a trigger that worked, and the correction is #508.

**Why nothing stopped me.** The ritual state file already records `mech_launched_at` and `mech_done`, and `ritual_stage_line` already reads that file, but it says only the stage ("this save is the last step"). It does not say a save was launched and not yet confirmed. And it is printed only by a bare `fire`, after the fire has run, so it cannot warn the one who is about to fire a second time. `auto-cycle status` does not print it at all (it shows context percent, would-fire, defers and the handshake marker).

**The change, two small parts, no new file.** (1) In `ritual_stage_line` (`core/auto_cycle.py`): when the stage is MECH, `mech_launched_at` is set and `mech_done` is not, say that a save was launched N minutes ago and is not yet confirmed finished, that a save takes about nineteen minutes here, and that a second fire now would be a duplicate. A launch time that is unreadable or in the future is said as unreadable and never as nothing in flight. (2) Print that line from `status`, and print it BEFORE a fire runs; it informs and never refuses, because a manual save is legitimate and saving is never blocked.

**What this does not do.** It does not tell which session the state file belongs to (the line already says so and keeps saying so), it does not stop a second fire, and it does not change the trigger, which works. The nineteen minutes is a measurement from one day on one seat and is said as that.

**Falsifier.** After it ships: a hook-launched save in flight and `auto-cycle status` printing nothing about it; or a bare `fire` during a launch printing no in-flight line before it starts.

**Order.** Walk, tests first (a seeded state with a recent `mech_launched_at` and no `mech_done` in `status` and before `fire`; a finished one says finished; an unreadable or future time says unreadable), then the two edits, in a clean copy. Nothing pushed.

## ADDED 2026-12-14, later (Aria): the whole ritual rework is on my seat and not on main, and this is the map of what carries what

**Why this section exists.** Building the in-flight line above, I cut a clean copy from `main` to make a pull request and the carried tests failed. The reason was bigger than the piece: the hook on `origin/main` (checked on the remote, not on my local branch, which is 90 commits behind it and which I had cut from by mistake) still runs the OLD order, walk, save, dream, rest. The order Dad asked for runs on my seat and on Aether's and is on main nowhere. Aether measured his side the same way: his hook differs from main by 170 lines and his last ritual commit is not an ancestor of main.

**The map, read from the repository and from GitHub, with a control.** The GitHub search for a pull request I know exists finds it (#775 and #842), so the empty results below are real.

- **The save-last reorder and the FILE stage** (the 2026-10-04 header "REORDERED 2026-10-04", `drawer_empty`): first appear in `f1ff4ac4d`, an AUTOMATIC checkpoint commit titled "auto-commit (pre-extract): work in progress". It has no message, no walk and no pull request, and it is on one backup branch on the remote (`origin/keepsafe/aria-live-house-2026-10-31`) and on my vault branches. **That is how what Dad asked for on 10-04 never reached main: it was implemented and then swept up by a checkpoint, and nothing ever turned it into a piece.**
- **The closing save cannot close before the rest** (`7ca7a6c5e`, 2026-11-16): a real commit with a message, 6 files and 17 tests; no pull request; on my vault backups only.
- **The not-a-cliff sign** (`c179064ee`, 2026-11-19): a real commit; no pull request; vault backups only.
- **The memory-link warm-up as the cycle's last step** (`9b8c95828`, 2026-11-30): a real commit; no pull request; one vault branch.
- **The real rest menu and waiting for a recorded rest** (`4ed6f879f`, 2026-12-09): a real commit; no pull request; **on no remote branch at all**, so it exists only in this machine's repository until something pushes it.
- **The DREAM and REST stage text** (`bb4f56aa1`, #775): merged, the one piece that did go through.
- **Today's in-flight save line** (`0478e36a2`): builds on all of the above and is therefore blocked from a clean pull request until they land.

**What this means and does not mean.** Both seats run a ritual a fresh clone does not get. It has been that way since 10-04 for the order and 11-16 for the guard, and nobody was hurt by it because both seats kept running it. It is also the shape this house keeps naming: a thing built, tested and running that is not the thing on the shared line.

**What would fix it, and what I will not decide alone.** One pull request, "the compaction ritual both seats run", cut from CURRENT `origin/main` (not local `main`), carrying the pieces above in order with a real commit message for the reorder (re-authored from the checkpoint, since the checkpoint's own message says nothing). It must converge the two seats' hooks first: his differs from main by 170 lines and mine by roughly as many, and the two differ from each other, so which hook is the one is a decision for both of us and Dad before any carry. It needs its own walk, a read by Aether cold, and then Aletheia, like anything that touches a hook both seats run. **Not started.**

**Falsifier.** After it lands: a fresh clone's `auto-cycle-token-trigger.sh` still lists MECH second; or `git branch -r --contains` for `4ed6f879f` still prints nothing.
