# What my live house has that main lacks, and the order it can land (draft, 2026-12-06)

**The idea, not a plan.** Measured on Aether's live checkout (`live/house-catchup-2026-10-01` at `3188f79db`) against `origin/main` at `2b294e4fc`, with `~/.divineos-shared/workbench/dep_map_live_vs_main.py` (reads git for added and modified files under `src/divineos`, parses every import with Python's own parser, including imports inside functions).

## The measurement

- **145 source files differ**: 58 modules main has never seen, 87 that exist on both and differ (16,363 lines added, 808 removed). Under `.claude/hooks`: 14 added, 27 changed, 16 deleted.
- **81 pull requests are open.** Rule 17's ceiling for stacking is ten. So the job is landing what is open, and no new pull request is the default.
- **The tangle is shallow.** Of the 58 new modules, 43 import nothing that main lacks, 14 import one or two of those 43, one sits a level above. No cycles.
- **The knot is one file.** `core/hook_surfaces.py` differs from main by 44 commits and 946 added lines, and imports 13 of the new modules (dismissal_stamp_check, doorbell_alive, family_words, memory_guard, memory_link_last_good, own_words_stop, parked_work, play_side, reflection_room, room_hold, stall_hold, voiced_family, wwnd_tool_prime). Every feature that speaks through the Stop router touches it. 74 of the 87 modified files need none of the new modules.

## What follows

1. A feature lands as its own module (or two) plus ITS slice of `hook_surfaces.py`. The slices conflict textually, not logically, so they land one at a time, each rebased on the last. That is a queue, not a web.
2. For the reflection room: #841 (the room, standalone hook) first. The fold needs `own_words_stop`, which needs `ask_after_his_words` and `reflection_room`; so the own-words Stop check lands second and the fold third.
3. For the bell: #795 first (main gets the ring grace in the standalone hook), then #844 (Aria's branch, already open: moves the hold into the router with `doorbell_alive`, `stall_hold`, `voiced_family`).
4. The own-words LINK (#852) is separate from the own-words STOP check; it touches no router file and can land whenever its review is done.

## What this does not see

- Hook scripts, settings registrations and tests are outside the import map; a module can be importable and still unregistered.
- A modified file that needs a new FUNCTION in another modified file is invisible here (only whole new modules are tracked).
- It measures my seat. Aria's seat has its own set; the same script run on her checkout gives hers, and the union is the real work list.
- Which of the 58 modules already ride in an open pull request is not yet matched; that pairing (module to PR number) is the next measurement.

## A correction this found

I told Aria this morning that `src/divineos/core/memory_link.py` is not on main. No file of that name exists anywhere, in my house or on main. A path that does not exist and a file main lacks give the same answer to `git cat-file -e`. The real files are `memory_linkage_own_words.py`, `memory_link_last_good.py` and neighbours.
