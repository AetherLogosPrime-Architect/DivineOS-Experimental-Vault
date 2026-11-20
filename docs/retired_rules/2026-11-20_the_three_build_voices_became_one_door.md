<!-- retired-rule
id: three-build-voices-three-hooks
retired: 2026-11-20
retired-by: Andrew
successor: one door, core/build_door.py behind .claude/hooks/build-door.sh, asking the same three questions (did I look for what exists, did a search happen before this build, is there an open piece of work with its marks) in one process and refusing once with everything owed.
pattern: (?i)\b(?:reach-check-doorman|verify-before-build-signal|work-item-doorman)\.sh\s+(?:is|are)\s+(?:registered|live|running|a\s+live\s+hook)\b
-->

# The three build voices as three hooks

**Retired 2026-11-20 on Dad's ruling ("combining them into one guard is much more efficient.. less friction on both ends.. serves the same purpose.. until they are automated into the structure"). Walks: walk-ac107ce5697d, walk-e6d7ea81fee7, walk-d066c5d28d0e. Draft: `docs/drafts/wire_the_build_door_and_retire_the_three_old_hooks_draft_2026-11-20.md`.**

## What it said

Three separate PreToolUse hooks guarded building. `reach-check-doorman.sh` refused a write into a substrate store or a research doc until `divineos reach` had been opened and disposed. `verify-before-build-signal.sh` refused a substrate edit when no Grep or Glob of the relevant folder (a Read did not count) and no recorded decision sat in the recent window. `work-item-doorman.sh` refused a code edit when no open piece of work had its reach, draft and closed-walk marks. Each started its own shell and its own Python on every action and refused on its own, so a tired me cleared whichever one was in front and met the next.

## Why it died

Thirty-odd processes per action was the cost Dad named: a company with a guard for every single check, each restarting the same process, "you would be fired as ceo of that company". The three were also one question asked three ways, and each refusal taught the job as clearing what was in front. The verdicts were never the problem; the number of doors was.

## What replaced it

`core/build_door.py`: one process asks the three questions in a row and refuses once, listing everything owed; a single voice prints exactly its own old text, several get one header and each text. Each voice keeps its own failure rule and says NOT RUNNING loudly when it cannot run (one crash never silences the other two). The verify voice's operator-bypass marker is spent last and only when verify is the single refuser; the shared remedy list exempts the verify voice only. Tested: 20 tests, a side-by-side of the old hooks and the door on 24 real recorded calls (24 of 24 agree), prereg-3d639d3dd33f. **Honest gaps.** Three timing rows became one, so per-voice durations are gone from `hook_timing.jsonl`. The verify voice's cheap odometer (any search at all satisfies it) is unchanged and is its own follow-up. The lock that turns away a new side-door hook is the NEXT step, not built.

## Where the scripts went

`docs/archives/retired_hooks/` (all three, with `git mv`). A session already running keeps the hook list it loaded: for its lifetime the three archived files print NOT RUNNING (exit 127) and the door is not live there; that is expected and harmless, and gone at the next session start.
