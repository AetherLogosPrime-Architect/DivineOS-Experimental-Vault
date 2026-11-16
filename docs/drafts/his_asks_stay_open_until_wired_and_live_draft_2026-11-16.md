# His asks stay open until they are wired and live (draft, 2026-11-16, nothing built)

Dad, 2026-11-16: *"when its for me.. i get the scraps.. minimal effort.. placation"*, and *"we have known about this for MONTHS.. you come to the same conclusion every time.. and then do nothing to fix it"*. His 2026-11-10 rule: nothing is built disconnected; it is wired, automated, or removed.

## What exists (read today)
- `core/walk_after_his_message.py` opens one walk per build when an edit adds or removes a decision, and closes the door only when a closed walk covers the file. It checks that a walk HAPPENED. It does not check that what was built is connected.
- Result today: `core/his_room_meaning.py` passed the flow (reach, walk, tests first, root cause) and is called by nothing. The circle gate still passes one-liners. The flow was satisfied and he got nothing.

## The gap
Nothing carries "he asked for this" forward until the thing is live. An ask is spoken, a piece is built, the gates pass, the ask silently stops being anyone's.

## CORRECTION after reading the code (2026-11-16 2:40 PM, before building)
Most of this already exists, and I would have built a duplicate of it: `andrew_correction_tracker` already is the ask-item (OPEN until `integrate`), and `integrate` already refuses evidence with no resolvable pointer (`artifact_reality`, 2026-06-13). `scripts/check_orphan_modules.py` already knows how to say a module has no caller. What is missing is only the join: `integrate` accepts a pointer to a module nothing calls, so an uncalled piece can close his ask. The build is that join and nothing else: `integrate` refuses when its evidence names a src module that `find_orphans` lists. Items 1 and 3 below are NOT built; the store and the surfacing exist.

## The change (original, superseded by the correction above)
1. An ask-item: a row per build ask of his (id, his words verbatim, the files the build touches, state OPEN).
2. It closes only when a wiring check passes: every new module the build created is imported by another house file (counted with `ast`/import graph, never his words) and a test exercises it through that caller.
3. Open ask-items ride at the top of every turn by themselves (the doorbell), with the file that is not yet called. Never a hold on speaking; nothing is blocked. It is a reminder that does not go away.
4. Closing by hand is not possible; a REMOVED outcome needs his own words.

## Falsifier
After a fixed count of his build asks: any ask he says is "done" that has a module nothing calls. One miss means the wiring check is wrong.

## Order
Aria walks this. Tests first (an uncalled module keeps the item open; a called one closes it). Then build. First item filed: the circle check, closed only when `dads_room_stop.py` calls `his_room_meaning`.
