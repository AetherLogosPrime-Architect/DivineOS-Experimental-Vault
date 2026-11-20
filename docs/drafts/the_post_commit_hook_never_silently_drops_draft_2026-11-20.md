# The post-commit hook never silently drops: three repairs (draft, 2026-11-20, Aria)

Dad, 2026-11-20: a hook timed out on screen; *"it shouldnt happen at all.. is there a way to prevent it from timing out?"* and after my plan: *"at very least it should have tried again, otherwise the hook is just gone and what it was trying to do gets past it"*. He also said it may have been the restart: it popped up right after the machine came back.

## What the log actually says (measured 2026-11-20, `~/.divineos/hook_timing.jsonl`, rows since 11-19)

`post-commit-auto-close.sh` ran 470 times. 55 "started with no end" rows looked like kills. 57 of 470 hook processes wrote TWO start rows, so they are the same artifact, not hangs: the script sources `_lib.sh` twice (line 12 and line 102), each source writes a start and installs an EXIT trap, bash keeps one trap, the first start is orphaned. I found and fixed exactly this on 2026-08-24 (commit `50fcb131`, 1153 phantom hangs); that commit lives only on `aria/resolve-406-merge` and never reached main, so the fix was lost. The one real kill Dad saw at 07:19 was real: the first slow-path run after the restart.

Second finding: the script's "did HEAD move" memory is ONE file, `~/.divineos/post_commit_auto_close_head`, shared by both seats. My HEAD and Aether's differ, so each alternation of one seat's Bash call after the other's finds a "new" HEAD and runs the slow path (`divineos goal auto-close` plus a second python start). 93 alternations in the log, against 19 real commits of mine. The slow path is the only part that can approach the 10 second limit.

Third: it records HEAD BEFORE it runs, on purpose, so a kill does not make every later Bash call retry (the hot loop the gate exists to remove). The cost is the one Dad named: a killed run is never retried, so the goal auto-close for that commit is lost.

## The three repairs

1. Bring back the double-registration guard from `50fcb131`, unchanged, in `_lib.sh`. It was written, tested and measured; the house already had it.
2. Key the HEAD memory by checkout (a short hash of the repo root in the file name), so the two seats stop triggering each other.
3. A retry that cannot hot-loop. The slow part runs under a self-timeout of 7 seconds, inside the harness's 10. HEAD is recorded only after the run finishes, with an attempt counter per HEAD: each Bash call retries until it succeeds or reaches 3 attempts, then gives up loudly (one line into the existing hook log, "gave up after 3") and records HEAD. A timeout is therefore a measured event that retries, not a silent drop.

## What it does not do

No change to what auto-close does or to the no-goal notice. The harness timeout (10) is left alone; the hook now finishes under it by its own clock. The retry has a hard cap so it cannot become the hot loop it was built to avoid.

## Proof of done

The real hook, run twice in a row with the seats' HEADs different, runs the slow path once per seat and not on every alternation; a slow-path run writes one start and one end; a simulated slow step (a stub `divineos` that sleeps past the limit) ends cleanly at the self-timeout, is retried on the next call, and stops after 3.
