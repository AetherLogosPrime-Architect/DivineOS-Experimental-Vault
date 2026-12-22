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
