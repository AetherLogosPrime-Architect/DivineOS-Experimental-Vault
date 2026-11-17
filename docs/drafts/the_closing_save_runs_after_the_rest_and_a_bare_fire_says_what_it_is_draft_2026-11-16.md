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
