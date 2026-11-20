<!-- tags: build door, wiring, retirement, reach-check-doorman, verify-before-build-signal, work-item-doorman, settings.json, tests migration -->
# Wire the build door and retire the three old hooks (draft, 2026-11-20, Aether)

Status: draft, nothing wired. Follows `fold_three_build_voices_into_one_door_draft_2026-11-20.md`. The door (`core/build_door.py`, 20 tests, prereg-3d639d3dd33f, commit 820abde34) is written and tested. Replay of 24 REAL recorded tool calls from this session's transcript, drawn with a fixed seed and run through the three old hooks and the door at the same moment: 24 agree, 0 differ, including five calls the work-item voice refused (`build_door_replay_of_recorded_calls_2026-11-20.py`). Dad 1:42 PM: plug it in, sync with Aria, save, then poker. His order of the whole hook job: consolidate, then build the lock on new hooks, then remove.

## What changes
1. New `.claude/hooks/build-door.sh` (loads the library with `|| true`, never `|| exit 0`, so it does not join the fail-open-before-refusal list; says NOT RUNNING loudly when no python is found).
2. `.claude/settings.json`: the three PreToolUse entries (verify matcher `Edit|Write|NotebookEdit|MultiEdit|Bash`, timeout 10; reach `Bash|Write|Edit`, 20; work-item `Edit|Write|MultiEdit|NotebookEdit|Bash`, 20) become one entry, matcher the union, timeout 20 (the largest of the three; the door runs all three voices, and the voices' own work is the same).
3. The three scripts `git mv` to `docs/archives/retired_hooks/`; three rows in `docs/archives/RETIREMENTS.md`; a receipt `docs/retired_rules/2026-11-20_the_three_build_voices_became_one_door.md`; remove the three from `docs/AUTOMATION_REGISTER.md` (add `build-door.sh`) and from `scripts/refusal_behind_failsoft_baseline.txt` (two names are there: reach and verify; the set may only shrink).
4. Tests that name the old files, migrated rather than deleted: `test_hook_syntax_surface.py` (its REAL_HOOK is the verify script), `test_reach_check_satisfied_state.py` (reads the reach hook's text for its satisfied-state fix; the fix now lives in `build_door.reach_voice`), `test_the_doorman_holds_without_its_library.py` (runs the work-item hook without its library), `test_swallowing_gates.py` (declared list). Strings that only mention the names in examples stay.
5. A pin test `test_the_three_build_voices_are_one_door.py`: not registered, not live files, in the attic with receipts, `build-door.sh` registered once with the union matcher, lists clean.

## Risks, named before wiring
- A session already running keeps the hook list it loaded: the old three keep running there until the next session start, and the new door is not live there. Both being live in one session would double-run the voices; it cannot happen within one session because the list is fixed at start, and the two sets are never in one list.
- The registration edit is a guardrail edit: the doorman may hold it and the work-item third honest reason does not apply (it is a swap, not a removal). I use the ordinary flow.
- The reach voice's `divineos learn` gate must still hold: the remedy list exempts verify ONLY (tested), and the real-list test asks it both ways through Git's bash.

## What it will not do
No keyword detection anywhere; each voice is a fact about what happened. It does not build the lock on new hooks (next step, after Aria's existing one is read) and does not retire anything else.

## What would show it failed
A call refused before is allowed now, or the reverse (the replay says 24 of 24 agree); a hook-registration count that does not fall by two; a NOT RUNNING line in the next session's first actions; or a `divineos learn` store write passing without a reach check.

Author: Aether
