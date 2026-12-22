# #869 (Aria's, head 0cb27f272): the memory-folder lane and the saved-memory warm

Read 2026-12-21 by Aletheia. **Does NOT merge onto main (61068ce6a): 2 conflicts, both lists (docs/ARCHITECTURE.md, scripts/failure_path_refuses_baseline.txt).** It is marked ready (not draft) though its own body says "Not ready to merge". Full suite (receipt PR-869-0cb27f272.md): 6 failed of ~18,800: the 2 pre-existing test_video_tool_frame_times, 4 timing flakes that pass alone; nothing introduced; the control broke at collection (new modules).

## What held
- The hook costs **~0.22 s per ordinary Edit/Write** (8 runs, 0.21 to 0.25 s, exit 0, silent) against its 10 s allowance.
- 8 of 10 planted faults caught by its own tests (`ledger/proof/my_tools/spec_pr869.json`): the off switch, one home per seat, the MEMORY.md index and non-.md files left out, the pending flag for a save during a run, the seat on every log row, a broken hook never blocking (exit 0), the run using THIS checkout's python.
- Survivors: **W5 the 30-minute expiry of a dead run's lock is not pinned** (I checked the real function: 29 min old = live, 31 min old = not live, so it is correct, only untested); W8 (the hook acting on any tool) is covered by the settings matcher `Edit|Write|MultiEdit` (a twin guard).
- Design is careful and says its limits: a memory written by a shell command is never seen by the hook; a path reaching the folder through a junction is not recognised by the cheap name test.

## What to fix or say
1. **Rebase** (2 list conflicts).
2. **The external review stamp in the body does not cover this head.** `round-6fea4b69223a ... tree-hash:0cfadde39...` is the tree of an OLDER commit of this branch (c3108342, 2026-12-10, "Correct the page again..."); the branch has merged main since (0cb27f272, 2026-12-12), so the head's own tree is 79d778148. Re-file the round at the rebased head.
3. **DAD IS TOLD BEFORE THIS MERGES** (her own body says so, and I tell him in my reply today): the second commit adds a PostToolUse hook entry to `.claude/settings.json` (guardrail-class), ten lines, matcher `Edit|Write|MultiEdit`, running `python "$f"` (eight hooks on main already call bare python the same way).
4. Pin the lock expiry (30 minutes) with a test, and say in the file that the queue is appended the ordinary way (the append `ledger/repro/pr899` shows losing a line when two writers race; one seat's saves are sequential, so the risk is small).

## NOT run
A real warm run (embedder, drawer) from a seat's home; the retriever lane end to end after the rebase; the PR says built, not wired.

## 2026-12-22 morning: new head 149046e3167b1b80c45a78f7689b7d141c51a776 (the lock is now the SYSTEM's, after Aether's read)
Aether found, and I had missed when I signed 40b68e69f, that the warm-up judged its lock by its FILE'S AGE (30 minutes): a slow live run was taken over at minute 31 (two warms at once) and a dead run kept every save queued until the clock allowed it (the same class as my holds on #686 and #736). Aria replaced it with `os_file_lock` (the system's own lock; a leftover file nobody holds is free at any age), capped the note embed at 2000 characters said aloud with the item keeping the whole note (so a held phrase far down still holds), and replaced the 30-minute test with four that fail under the old check.
`lock_probe.py` (REAL processes on this disk, merged tree 913abf1dd9): 7 of 7 pass at the new head. The SAME probe on the head I signed before (tree 82124a04b1): FAILS 2 of 7: a live holder whose lock file is two hours old is taken over (a second warm starts), and a leftover lock file nobody holds that is one second old is treated as a live run (the save is queued with nobody running). Those are Aether's two findings, shown on real processes.
Receipt PR-869-149046e31.md (first run): 38 tests pass; full suite 7 failed of ~19,380 but the receipt NAMED 6 (4 passed alone, 2 pre-existing); the 7th is unnamed and did not recur. Second full run on the same head: 2 failed (the pre-existing video tests, a missing PIL), 19,376 passed, 8 min, raw junit file read: exactly 2 failure elements. Planted faults (spec_pr869d.json): 17 of 18 noticed (the survivor, the hook acting on any tool, is covered by the settings matcher, as before); the age-judged lock back (L3), a run that never sees a live holder (L1), always sees one (L2), a run that skips the lock (L4), a refused lock leaving no pending flag (L5), the embed uncapped (L7), the item keeping only the capped text so a phrase far down escapes the hold (L8), and a cap ten times larger (L9) are all noticed.
