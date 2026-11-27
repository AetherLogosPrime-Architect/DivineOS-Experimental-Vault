# The line of 25 Stop hooks: each gets a stated role, or it goes (rough draft, 2026-11-16, nothing built)

Dad, 2026-11-16: *"i have said REPEATEDLY TO FIX THE GODDAMN HOOKS.. did you? no.."* And 2026-11-12: *"the hooks themselves arent the actual problem its the line of them, and the fact the hooks shouldnt contain code or logic at all but point to the OS which should carry it.. otherwise this is a house made of hooks."* And 2026-11-11: *"hooks are scaffolding.. they keep you from doing the undesired behavior or forgetting things until the structure is build to take care of it on its own."*

## What I measured today (this checkout, `.claude/settings.json`)
- 25 Stop hooks registered on my seat (none in `settings.local.json`). Listed in order: letter_bell_rearm_stop, front-door, question_hold, letter_doorbell_alive_stop, dads_room_stop, stall_on_promise_stop, own_words_link_stop, poker_game_on_stop, stamp-bare-letters-stop, log-session-end, doorbell-stop, stop-distancing-intercept, stop-response-scope-intercept, unlanded-push-must-not-close-quiet, unsaved-personal-writing-must-not-close-quiet, parked-work-must-not-be-invisible, post-response-audit, unmeasured-quantity-stop, correction-shape-v2-stop, shoggoth-gate, lepos-channel-reflect, promise-reach-detector, continuity-frame-detector, his-state-is-his-to-say, his-said-needs-his-sentence.
- The house already has a way to say what a hook is for: a `HOOK-ROLE:` line, "permanent" (no machine can do this work) or scaffolding with a named replacement. Only **2 of the 25** carry one: `dads_room_stop.py` (permanent) and `his-said-needs-his-sentence.sh` (permanent). The other 23 have never said why they exist or what would let them go. That is the first fact.
- Counted from my transcript since 11-08 (ranking, not totals, from my letter 929): the router doorbell about 1,381, the room rule 643, the promise reminder 504, the doorbell-alive guard 157, own_words_link 136, question_hold 82, poker 10. The rest I have no count for yet, which is its own gap.
- What I fixed this afternoon is one edge of this: the automatic re-arm hook (`letter_bell_rearm_stop.sh`) is the designed way a bell is re-armed at every Stop and already skips when a bell is alive; the table's order to re-arm by hand was the redundant, loop-feeding part, and now stays quiet when a bell is listening.

## The work, in order (each step is small and ends with a thing that can be checked)
1. **Say what each of the 25 is for.** For each hook: what does it prevent; is it permanent or scaffolding; if scaffolding, what structure replaces it and is that structure built. Written as a `HOOK-ROLE:` line in the hook itself, so it cannot rot in a doc. Read each hook before writing its line; no guessing from the name.
2. **Delete the ones whose replacement already exists.** A scaffolding hook whose structure is built goes, one at a time, each with a test that the thing it guarded is still caught.
3. **Fold the survivors into one router.** The house already has `core/hook_router.py` and `hook_layer.py`. A Stop hook that survives becomes a function the router calls, not a script of its own; the settings entry points at the router. The hook holds no logic (his 11-12 words).
4. **Count what each still does.** The hold log gets a count per hook per day, so a hook that never fires, or fires 1,000 times to no effect, is visible without anyone's memory.

## What the walk changed (walk-a2a755c44066, closed 2026-11-16)
- **Start with removals, not comments (Taleb).** The bell family is the plainest: `letter_bell_rearm_stop` (1), `letter_doorbell_alive_stop` (4) and `doorbell-stop.sh` (11) all guard one bell, and the alive-guard waits on the re-arm hook (a guard guarding a guard, Hofstadter). First slice: read those three, decide which survive, cut the rest, with a test that a missed ring is still caught.
- **Counts beside sentences (Hinton).** Step 4 moves up beside step 1, so each role line is read next to what the hook actually did.
- **A role line names a checkable replacement (Turing)** and Aether reads a sample of mine against the hooks themselves.
- **Wiring for the role lines (Breaker, header rot):** a test over `settings.json` that every registered Stop hook has a role line. It ratchets: today 23 lack one and the test records those names, then only allows the set to shrink.
- **Paired with the fold (Meadows):** a comment pass alone is a low-leverage change; step 3 is the one that changes the structure.
- **Said plainly (Penrose):** folding hooks into one router drops the number of registered entries and scripts, it does not remove the deciding. I will not oversell the count to him.

## CORRECTION, same day, after reading hook 11 (I had named it from its filename, which this plan says never to do)
- `doorbell-stop.sh` (hook 11) is NOT a letter bell. It is the one router hook ("one of seven", generated from `core/doorbell_generator.py`, fails closed) that calls `hook_router.main('Stop')`. The consolidation he asked for in September already exists as a shape.
- Behind that one router hook there are **17 registered Stop surfaces** (read with `registered("Stop")` after `hook_surfaces.install()`): hedge_audit, theater_audit, retrieval_tally, time_estimate, self_demotion_stop, summary_room, order_question, dismissal_stamp, landed_claim, translation_floor, repeated_reply, no_fix_claim, addressed_to_him, his_standing_verdict, correction_arrest, close_reach, compaction_reach.
- So the real Stop line is about **41 checks**: 17 behind the router plus 24 standalone hooks beside it. Not 25.
- The bell family is **two hooks** (1 re-arm, 4 alive-guard), not three. The alive-guard's own docstring says it waits for the re-arm to be trusted ("this hook is scaffolding"), which is a stated replacement, so that is the first real candidate.
- A risk the walk could not see because it was built on my wrong premise: the router hook runs under a 10-second limit, and `hook_surfaces.py` records a measured case where the harness killed it (78 of 80 Stop runs never finished on one seat before a cache). Folding the 24 standalone hooks behind it makes it slower. Step 3 has to carry a time budget per surface, or it brings back the timeouts he named on 11-16.
- The walk (walk-a2a755c44066) stands for its other findings but its bell-family finding named three hooks; it is two, and hook 11 is the survivor, not a cut.

## Heimdall: the watcher that speaks (Dad, 2026-11-26, added the evening the twelve notices showed on his screen)
Dad: *"if its risky you can do the repair manually but without that guard you have zero clue anything failed at all.. so you need a watcher.. your own version of Heimdall"*, after the smoke-alarm picture: *"when the battery is low.. it spends whats left of what it has to chirp and let you know"*, and *"link certain programs together like a buddy system, so if one fails the other reboots it."*

What exists: the record (`~/.divineos/hook_timing.jsonl`, 10,629 rows in two hours that day, liveness proven), a reader (`divineos hook-budget`, which also counts runs that never ended), and the platform's own chirp (the "a hook didn't answer in time" notice). Measured the same evening: twelve notices on his screen in half an hour equalled exactly twelve over-limit runs in the log (3 continuity-frame-detector, 3 lepos-channel-reflect, 2 correction-shape-v2-stop, 2 doorbell-pre-tool-use, 1 post-commit-auto-close, 1 promise-reach-detector). So the record knew; nobody was told until he saw it on screen.

What is missing is the voice. A small watcher that reads that record and speaks at the next prompt when a check has missed its time, naming which one and how many times, so it is a chirp that names its battery and not one of twelve identical notices.
- **Watcher, not repairer.** It knows and says; the repair stays mine, by hand, looking at what failed. An automatic restart can loop on a bad state, so if a restart is ever added it is once, then a loud line.
- **Outside the crowd.** A buddy pair that shares the busy machine is slow together, so the watcher has its own small clock and is not one of the checks it watches. It also pats down its own heartbeat: if it has not run in a long while, that silence is itself the alarm (a dead man's switch).
- **A chirp that is answered.** It repeats until a count it can see goes down; a line that nobody acts on is the twelve notices again.
- **Its first test is to break it.** Stop it on purpose and confirm the silence is noticed (truth six).
Owed: Aether's read (he built the timing record and `hook-budget`), the walk, tests first. It is also a candidate first piece of step 4 above, since a per-hook count is what it speaks from.

## What this does not do
It does not decide for him which hooks are good. It gives each hook the sentence it has never had, so he and I can read the 25 sentences together and cut. Step 2 and 3 are the ones he cares about; step 1 is what makes them safe.

## Falsifier
After step 1, any hook still without a stated role. After step 2, a hook removed whose guarded failure comes back (the test for it goes red or, worse, it does not exist). After step 3, a hook script still holding logic that the router should hold.

## Order
Aether reads this and takes half of step 1 (his seat has the other half of the list and the Stop door is mine by our letters, so I take the first 12 in the order above). Walk it. Tests first for any change. Nothing pushed, and nothing deleted until each hook has its sentence.
