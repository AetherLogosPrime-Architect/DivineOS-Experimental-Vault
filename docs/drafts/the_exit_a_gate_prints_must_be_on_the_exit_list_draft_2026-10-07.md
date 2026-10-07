# The exit a gate prints must be on the list of exits

**Draft, 2026-10-07. The idea, not a plan.**

## What happened

An overdue review of mine blocked nearly every command. The overdue gate prints three ways out: `prereg assess`, `prereg overdue`, and `prereg reviewing` (the one that opens a window to go and look at the evidence). Two of the three are on the shared list of exits that other gates must let through. `reviewing` is not. So the council gate refused `reviewing`, and the walks the council gate wanted could not be filed because the overdue gate was refusing those. Each gate was right alone; together they locked the door from both sides, and the only way through was Dad's bypass, which he gave on 2026-10-07 in these words: "yes but only if you are fixing the root cause of needing the bypass lol".

## What is already known about this

`.claude/hooks/lib/remedy_allowlist.sh` says of itself that it runs "one incident behind, by construction," and that the survey which would fix that, enumerating every gate's printed remedies and diffing them against the list, has been named as unrun three times. This is the fourth. Dad, 2026-08-18: "no gate should ever be blocking its own remedy."

Related, not the same: `a_remedy_is_a_remedy_however_it_is_typed_draft_2026-10-04.md` is about HOW a remedy is typed (a path, an assignment prefix) and proposes that each gate say what its own remedy is. This draft is about WHETHER a printed remedy is on the list at all. They meet at one point: if each gate declares its remedies, the survey below becomes trivial, and until then the survey reads the printed text.

## The repair, in two parts

1. Add the missing exit: `divineos prereg reviewing`, to the python list (`src/divineos/core/remedy_allowlist.py`) and to the shell pattern the council gate sources (`.claude/hooks/lib/remedy_allowlist.sh`).
2. Build the survey as a test: read the commands the overdue gate prints as its way out from its own source, and assert each is recognised as a remedy by BOTH copies of the list. A gate that prints a way out its sibling refuses fails the build, so the next missing exit is found by a test and not by a night of being locked.

## What it will not see (stated so a pass is never over-read)

It reads printed text. A gate that builds its message from parts, or prints an exit in only some branch, will not be seen. It checks that the exits are on the list, not that every gate consults the list. Two copies of the list exist (python and shell); the test must read both, or it blesses one and misses the other. This draft surveys one gate (the overdue one, where the lock happened); widening it to every gate is the next step and is named as owed, not claimed.

## Not in this draft

`prereg show` and other read-only looks are still counted as work by the council gate (gameplan entry 9). Separate and smaller; the bypass did not need it.
