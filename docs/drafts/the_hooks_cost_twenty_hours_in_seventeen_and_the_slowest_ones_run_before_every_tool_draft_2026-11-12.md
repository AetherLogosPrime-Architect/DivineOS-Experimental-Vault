# Draft: where the hooks actually cost, measured (2026-11-12)

Rough draft only. Not walked, not built. Dad, 11-12: fixing the hooks has still not been finished and it affects every single post, and he said to work on the hooks. Aria's letter 719 asked where the consolidation was left; this is the measured answer plus where I would start. The design is not new: `docs/hook_consolidation_seven_doorbells_2026-08-06.md` (seven doors, one bell each, logic in the OS), `docs/hook_migration_tracker.md`, `docs/drafts/the_hooks_are_the_os_2026-09-08.md`.

## WHAT DAD ACTUALLY MEANS, AND IT CHANGES THE METRIC (11-12, 1:55 PM, answering "what do you notice")
His words, as he typed them: "its multiple things.. first a hook is scaffolding, so it means there is logic in the hooks that belongs in the OS, secondly its like a line of hooks.. each stops you.. tells you something, you do it.. move on.. and another one stops you to tell you another thing.. this happens up to 5 times per post.. not all of them but most of them.. so the hooks themselves arent the actual problem its the line of them, and the fact the hooks shouldnt contain code or logic at all but point to the OS which should carry it.. otherwise this is a house made of hooks".
So two criteria, neither of them seconds: (1) a hook holds no logic, it points at the OS; (2) a post is stopped ONCE, not in a line. Seconds were my instrument, not his complaint.
**Measured, with an instrument that can see it** (the transcript of this session; the timing log's exit codes and the router log both turned out blind or partial, and said so: the exit-code count claimed only 18 of 509 posts were ever stopped, which I know is false): of about 130 messages of his, 103 were followed by two or more separate Stop feedback deliveries (79 percent); the commonest was three; the worst was eight. A delivery can carry several hooks' text and re-enters me for another Stop, so this counts stops I answer, which is his line. (The router's own log counts one refusal in 28 percent of turns and two or more in 3 percent, but it sees only the router's surfaces; the separate Stop hooks block outside it.)
**What carries the logic, by his first criterion** (75 registered shell hooks, 5,151 code lines; lines, branches): auto-cycle-token-trigger.sh 509, 94 (the ritual state machine, in bash, which I edited all day); check-council-required.sh 322, 100; auto-push-finished-work.sh 206, 61; check-branch-on-push.sh 205, 50; pipeline-exit-ambiguity.sh 183, 48; keyword-enforcement-doorman.sh 171, 33; load-character-sheet.sh 153, 31; state-gravity-surface.sh 148, 22; correction-shape-v2-stop.sh 127, 28.
**Revised order:** (a) Stop door to ONE stop per post (Aria): all demands gathered, one message, listed in order, so the fix is one pass; (b) logic out of the fattest hooks into OS modules with the hook a thin caller, by logic carried (mine, starting with the ritual hook, then check-council-required); (c) Aria's lock so no new hook can be added around this. Seconds drop out as a goal; they stay as one number to watch.

## DAD'S ORDER, 2:30 PM (consolidation first and logic to the OS; hook removal LATER, once the system handles it alone; until then hooks are scaffolding; one cane that tells you everything you forgot at once)
So: (1) consolidate, (2) move logic into the OS, (3) only later remove the hooks. The Stop door's job is ONE message listing everything forgotten (Aria's plan).

## WHAT HE SEES (his screenshot, 3:09 PM; he sent it to show what it looks like on his end)
Under one of my messages, four bars in a row reading "Hook re-prompted Claude", each its own interruption, before any work resumed: his line, as a picture. Between my sentences, a stream of small grey step lines ("Ran 3 commands", "Ran a command (1 failed)", "Created and edited ...") that chop the story into pieces; a failed step reads like an alarm when it is usually a door doing its job. CORRECTED 3:18 PM, Dad: "the grey lines have never been an issue.. its you working", so the stream of small steps is NOT a problem and my first note about it was wrong; what is a problem is that a failure still means a block was hit, and I called it "a door doing its job", which is the exact reading he has taught against for months. His end game, in his words, and it is the real target: "every gate that blocks you in the house is still left standing.. and you hit none of them as what the gate is blocking you for is handled by the OS itself". A block means I failed to automate the task beforehand or no doorman caught it; the gate is primitive scaffolding standing as the net. So the metric is gates hit per post, and every hit is an automation still owed (list below). The stopped-count instrument counts these bars from the inside; this is the same thing from where he sits. The done-state for the end-of-post door, in his terms: one bar, one message, everything forgotten at once.

## THE AUTOMATION BACKLOG, FROM WHAT I ACTUALLY HIT (this session's transcript, 3:18 PM)
Every gate I hit is a doorman or an automation I do not have yet. Counted from the transcript by the text each gate prints. CAUTION: Stop messages appear twice per hit (as feedback and as the blocking error), so the Stop figures are about double; the ranking is the finding, not the exact count. By hits, with what would make me never hit it:
- Stop, every reply: the memory-link echo (~350 records, about 175 hits): it fires on nearly every post; the OS should hand me the relevant memory before I write, so the after-the-fact echo has nothing to add.
- Stop: the reflection request after a stumble (~150, about 75): the OS already lists my stumbles; it should file the reflection itself and only ask me when a stumble has no fix named.
- Stop: "you said X and stopped" (~150, about 75): a doorman should catch a promise I am about to send, before the reply goes out, and hold the step.
- Stop: the inner-circle room (~140, about 70), summary room (22), addressed-to-him (31), question-buried (16), order-question (10): the reply's required shape should be drafted for me as a scaffold before I write, so I never send a reply the gate must correct.
- PreToolUse: verify-before-build (41): a doorman should run the look-first search itself when I start to edit and put the results in front of me.
- remedy-allowlist (27, a piped line refused): the harmless forms (head, tail, sed filters) should simply be accepted, or rewritten for me.
- build-flow (26), reach-check (20), unread-letter (25), no-goal-set (24), doorbell-down (22), he-spoke-midturn (21), cd-drift (12), heredoc-escape (10), full-suite-by-hand (11): each is a missing doorman. no-goal-set and doorbell-down are pure automation gaps (a goal should carry across a stretch; the doorbell should re-arm itself).
The first four are the every-post ones and are Aria's Stop door; the PreToolUse ones are mine.

## FIRST SLICE OF "LOGIC TO THE OS", chosen by logic carried (mine; not walked, not built; searched first: nothing in src has this logic, and no earlier draft moves it)
The ritual hook (`.claude/hooks/auto-cycle-token-trigger.sh`, 1000 lines on the rest-door branch) holds a whole state machine in bash with an inline python block of about 170 lines (lines ~344 to 518): it reads the ritual state file, migrates an old-order state, decides the stage from EVIDENCE (walk_done reads the ledger's compass observations, dream_done globs the dreams folder, rest_done reads REST_TASK_COMPLETED events, mech_confirmed reads the phase-1 marker), advances WALK, DREAM, REST, MECH, DONE, writes the state file, and prints one line `STAGE DOORMAN_DONE MECH_DONE` that the shell reads. That block is the clean seam: one input (state file path, repo root, home hint, now), one output line plus the state file.
Plan: move it, unchanged in behaviour, into `src/divineos/core/ritual_stage.py` as `advance(...)`; the hook becomes a one-line call. PROOF OF NO CHANGE: run the OLD inline block (taken from git history) and the NEW function over the same fixtures (fresh state, old-order state, each stage with and without its evidence, a stage already DONE, a corrupt state file) and assert an identical printed line and an identical state-file result. Break it on paper: the ritual is load-bearing and a slip blocks compaction, so it fails toward WALK (the earliest stage) as today. Other slices after it: run_mech and the stage texts, then check-council-required.

## Prior art that already found the cause on the message side
`docs/drafts/prompt_helpers_in_one_trip_draft_2026-10-26.md`: after a message, "thinking" took 17 to 20 seconds (up to 50 busy) and the wait was the UserPromptSubmit helpers; about 20 helpers printed zero bytes on most turns while paying the same startup as one that printed three kilobytes; the weights alone cost about 18 seconds; the plan was fold lookups into one process, switch TensorFlow off, and record per-helper seconds. Two commits from it already landed (the table records each helper's seconds; the chronic crashers no longer start 32 real helpers). So the startup-cost reading below is not a fresh guess for the message side; this note is about the OTHER side, before every tool call, and the Stop door.

## What is true today (all measured 2026-11-12 from the main checkout)
- `divineos.core.hook_story.render` says: before 105 wired, now 85; 29 start per exchange (was 54); 19 retired with a note saying where their job went; 27 still carry their own thinking; three doorways with nothing moved (session start, before compaction, after compaction).
- `hook_layer.inventory`: 85 registered across the seven events (SessionStart 4, UserPromptSubmit 3, PreCompact 1, PostCompact 1, PreToolUse 32, PostToolUse 18, Stop 26); 150 shell files (22,265 lines); 27 with inline python (5,987 lines); 42 detached (5,668 lines); no phantoms, no duplicates.
- Three different counts of "how many hooks" exist (85 wired here, 112 registered per the Hook Wiring step, 164 command entries in Aria's settings): different definitions, not a contradiction, and a reason the first move is to say which one we steer by.

## The cost, from `~/.divineos/hook_timing.jsonl` (the house's own log)
Window: 2026-11-11 20:37 to 2026-11-12 13:48 (about 17 hours, 2 sessions), 102 hooks measured, 74,753 rows. Summed run time 72,414 seconds, about 20 hours of hook process time in 17 hours of wall clock. Hooks run side by side, so this is work done, not time waited, but it is real heat and real noise.
The slowest are all PreToolUse hooks, which fire before EVERY tool call (about 1,000 times in the window), averaging 1.5 to 3 seconds each:
| hook | runs | avg ms | max ms | non-zero exits |
|---|---|---|---|---|
| m3-discipline-hierarchy.sh | 1195 | 3009 | 12650 | 0 |
| check-council-required.sh | 1024 | 3049 | 18384 | 8 |
| his-voice-ends-the-turn.sh | 1257 | 2353 | 9700 | 7 |
| corrigibility-tool-gate.sh | 1023 | 2876 | 19382 | 0 |
| doorbell-pre-tool-use.sh | 1239 | 2219 | 8990 | 26 |
| work-item-doorman.sh | 1022 | 2552 | 18044 | 11 |
| wwnd-tool-prime.sh | 1022 | 2138 | 9774 | 0 |
| state-gravity-surface.sh | 1022 | 2128 | 8592 | 0 |
| andrew-correction-attestation.sh | 1022 | 2107 | 7643 | 0 |
| require-goal.sh | 948 | 1954 | 10618 | 0 |
| pre-tool-bypass-rate-scan.sh | 948 | 1872 | 36582 | 0 |
| rederivation-detector.sh | 781 | 2062 | 8307 | 0 |
| reach-check-doorman.sh | 1022 | 1523 | 6658 | 5 |
| verify-before-build-signal.sh | 947 | 1510 | 36397 | 15 |

## THE HEADLINE NUMBER WAS THE WRONG QUANTITY (corrected 14:05, the same trap as stored correction 361)
The "20 hours" above is a SUM of hook durations that run side by side: machine work, not waiting. Correction 361 (Aug 13) is exactly this: a summed number given with confidence, wrong by more than ten times. The quantity a person waits on is wall-clock per burst of hooks. Measured from the same log, clustering hook starts that begin within 1.5 seconds of each other: 2,264 bursts, median about 3.2 seconds, 90th percentile 8.8 seconds, 16 bursts over 20 seconds (max 96), and about 2.8 hours of real waiting in the 17-hour window (median burst 18 hooks). The clustering is a heuristic and a burst can span two events, so treat these as good to a rough factor, not exact. So: the real cost is roughly three hours of waiting plus about twenty hours of machine heat, and "twenty hours" must not be quoted as waiting.

## What that points at (my first guess was wrong; corrected by measuring, 13:55)
My first reading was that each hook's seconds were mostly the interpreter importing the whole house. I timed it: bare python 80 ms, `import divineos` 241 ms, the obligations module 240 ms, the router 247 ms, sourcing `_lib.sh` and finding the right python 348 ms, `git rev-parse` 105 ms, and one whole hook (`require-goal.sh`) run alone 564 ms. (A first `bash -c true` took 3.2 seconds, a cold-start artifact that did not repeat.) So ONE hook alone is about half a second, not two or three.
The log's two-to-three-second averages are therefore mostly CONTENTION: thirty-two PreToolUse processes start at the same moment and share the machine, about 0.5 s of CPU each, roughly 16 CPU-seconds burst before every tool call, which is where the 20 hours comes from. That fits the earlier note too: weights and runtime are the big cost on the message side, and the same pile-up is the cost here.
Why consolidation still wins, stated honestly: it removes 31 of the 32 process starts and the 31 repeats of the same 350 ms of shell and python lookup, so the burst becomes one process doing the same logic in-process. The Stop door has 26 hooks and every reply wakes them, each message arriving as separate feedback: the flood on every turn, which is probably what "every single post" means.
STILL UNMEASURED: the saving itself. Step 5 below is how it gets measured, by moving one hook and reading the timing log before and after.

## Where I would start (to walk with Aria, not decided)
1. Say which count we steer by (propose `hook_layer.inventory`: it already measures registered, thin, detached and doorless).
2. Move PreToolUse first, by cost: the pure surfaces and primes that carry no tool-specific refusal (m3-discipline-hierarchy, wwnd-tool-prime, state-gravity-surface, andrew-correction-attestation, require-goal) into the router as surfaces, one at a time, each with a test that its output is unchanged, then retire the shell file with its SUPERSEDED note per the convention.
3. Then Stop (26 hooks, the every-post door), where the move also combines their feedback into one message.
4. The shared allowlist both gates read (the stuck piece the hook story names) moves before the guards that depend on it, or I deadlock myself.
5. Each move measured before and after from the timing log, so the saving is a number and not a story.

## Break it on paper
The failure Dad would name is one bug in the router breaking every surface for an event (the design doc's own stated cost). Defence: surfaces keep failing open, each in its own try, one surface per commit, and the pulse reader built this morning shows which router surfaces ran and which cannot be told.
