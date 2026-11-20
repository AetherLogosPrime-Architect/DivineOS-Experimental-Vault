<!-- tags: hooks, timeouts, a hook did not answer in time, did not check this action, doorbells, seven doorbells, migration, processes per action, windows process cost, run-tests, fail open -->
# Hooks time out because each action starts dozens of processes (draft, 2026-11-20)

Author: Aether, for Aria. Nothing built. Dad, 2026-11-20 10:54, sending a screenshot of my window under a stack of notices ("A hook didn't answer in time, so it didn't check this action", ten in a row after one test run): *"this is still an issue"*. He had already asked Aria that morning whether a timed-out hook could at least be made to retry; she fixed `post-commit-auto-close.sh` in her tree and noted the other slow hooks sit near their limits too.

## CORRECTION, 2026-11-20 11:25, before anything is built: this plan already exists, and I rediscovered it
After writing this I found the plan of record: `docs/drafts/the_hooks_cost_twenty_hours_in_seventeen_and_the_slowest_ones_run_before_every_tool_draft_2026-11-12.md` (it measured the same contention, and corrected its own first guess that the cost was import time), `docs/hook_consolidation_seven_doorbells_2026-08-06.md`, `docs/drafts/finish_the_hooks_move_wwnd_tool_prime_behind_the_router_draft_2026-11-15.md`, and my 11-14 letter splitting the work with Aria. The ceiling I proposed in plan step 4 also exists (`docs/hook_ratchet.json`, enforced at pre-commit). Progress is real but slow and mostly unmerged: 85 registrations on 11-12 are 77 now (Stop 26 to 18, PostToolUse 18 to 17, PreToolUse 32 to 30), as commits in my tree marked "used here first", not on origin/main and not in Aria's tree. Of the five PreToolUse gates named first on 11-12, two are moved (`wwnd-tool-prime`, `andrew-correction-attestation`) and three are not: `m3-discipline-hierarchy`, `state-gravity-surface`, `require-goal`. What THIS draft adds to the plan of record is only: the harness cuts a hook at its limit and fails open (a skipped gate is a gate that did not run), the 10,344-runs-in-three-hours count, the cold 5.5 s against warm 0.55 s gap, and the 42 versus 17 percent overlap with test runs. The plan below should be read as the plan of record plus those.

**First slice decided by a measurement, not a guess:** `m3-discipline-hierarchy` (Aria's count: the biggest single over-limit count) has exited non-zero 0 times in 1,374 runs over the 22 hours the timing log holds, median 1.4 s each, and it decides whether to fire by a word list (`build|fix|make|add|create|implement|write|wire|ship|land`) in Dad's last message, the keyword-detector shape he has refused. So the first question for it is retire or move, not move: does the build-flow doorman plus verify-before-build already cover the discipline it was built for (correction #194)? That is to be walked with Aria, with each lens opened in full.

## What the notice means, and why it matters beyond the noise
A hook that times out is a gate that did not run. "It didn't check this action" means a safety rail was silently absent for that action: the harness fails OPEN. Ten at once means ten rails off for one tool call.

## Measured this morning (read-only, `~/.divineos/hook_timing.jsonl`, last three hours)
- **10,344 hook runs in three hours** (about 57 a minute). `divineos hook-layer show`: 77 registrations, 30 on PreToolUse, 17 on PostToolUse, 18 on Stop; 142 shell files (20,834 lines), 40 never import the OS.
- **Warm, one gate is cheap; cold it is not.** `require-goal.sh` end to end: 5.5 s the first run, 0.53 and 0.55 s after. Python alone is 0.09 s and importing the gate module 0.26 s. In the live log the same family of hooks has a median of 2 to 5 s.
- **Many hooks touch their own limit in bursts.** 29 different hooks ran at 90 percent or more of their limit at least once (the limits are mostly 10 s). The prompt-time surfaces are the worst: `lepos-channel-surface` p95 10.1 s, max 13.9 s; `memory-link-surface` p95 8.3 s, max 11.8 s.
- **Slow hooks bunch up with test runs.** Slow hook runs (8 s or more, 132 of them) overlapped a run of the post-edit test hook 42 percent of the time against 17 percent for all other hooks, about two and a half times as often. The other 58 percent did not, so the test hook is a contributor and not the cause.
- `run-tests.sh` already runs in the background (asyncRewake, 2026-11-17) and only the matching test file, at normal priority, no xdist; but a test file that spawns many git processes (mine did, 25 s) makes process creation slow for everything else.

## The likely cause, and what I do not know
Process creation is the common cost: each action starts around thirty bash-plus-python gates, each of which itself starts git and python, on a Windows machine where starting a process is expensive, most of all cold or while anything else is spawning. I have NOT shown whether a security scanner is part of that: the 5.5 s first run against 0.55 s warm is the shape of one, but I did not measure it and it is a Windows security setting, which is Dad's to look at and not mine to change.

## What the house already designed, and where it stopped
`core/hook_router.py` and the September 2026 walk (`the_hooks_are_the_os_council_2026-09-08.md`): consolidate the ~100 registrations into seven doorbells, one OS-side router behind each harness event, each surface in its own fault guard. Dad called it a brilliant idea. The migration did not finish: PreToolUse still has 30 separate registrations. That walk's Dekker finding is the reason: adding a hook is still one file and one settings line, migrating is a five-step path, so under pressure the one-step path wins "while the person still believes in the five-step path"; 405 of 612 tool calls were over a 5,000 ms budget then and nothing refused.

## The plan, to be argued with (yes/and, in order)
1. **Stop the false kills now.** Take Aria's post-commit hook change (per-checkout key, retry on timeout, a log line when it gives up) onto my seat.
2. **Make the test hook a good neighbour.** Run its pytest below normal priority, and measure whether the overlap falls. Small, reversible, and it tests the cause.
3. **Finish the migration, which is the real fix.** Fold the PreToolUse gates behind the one router so an action starts a few processes, not thirty; keep the fault guards. Start with the gates that share the most work, measured by the timing log, and retire the shell registration after each is proven to fire.
4. **Make migrating cost no more than adding** (Dekker): a registration beyond the migrated baseline needs a recorded reason, so the one-step path stops winning.
5. **A gate that did not run must be visible, not quiet.** Today the notice is the only trace. The timing log can name which gates were cut off on which action, so a skipped gate is a finding someone reads (and the next action can re-run it).
6. **Ask Dad, in plain words, whether Windows Security is scanning each new process**, since it would explain the cold-start gap and is his setting.

## What it does not do
It does not make a timed-out gate run retroactively. It does not touch the audit chain. It will not reach zero notices on this machine until the migration is far along; the first two steps should move the number and I will say whether they did.

## What would change my mind
The timing log showing the slow hooks are slow for a reason other than process creation (one module import that is heavy, a network call, a lock), in which case that is the fix; Aria seeing that the router cannot take a gate without losing its fault isolation; or Dad saying the scanner is not involved.

## Next, in his order
Walk this draft (each lens opened in full, by the structure I just built), send to Aria, then build step 1 and 2, measure, then the migration slices one at a time with tests, then audit.
