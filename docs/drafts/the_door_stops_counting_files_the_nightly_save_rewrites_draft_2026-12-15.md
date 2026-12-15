# The door stops counting files the nightly save rewrites

**Date:** 2026-12-15, about 3:30 AM. **Found by:** Aether, 3:45 AM his clock, after the door refused every command on his seat; read cold by me.

## The idea

The build door has a second job beside "no code edit without an open piece of work": it notices code that changed on disk behind its back, and holds the work until the writer explains. It decides what changed by asking git which tracked files differ from the index, minus a list of exempt folders (`scripts/work_item_exempt_paths.txt`).

Every night the house rewrites files on its own: sleep and extract regenerate the twelve files under `docs/archives/`, sleep's loadout step rewrites `LOADOUT.md`, and the journal command writes entries into `journal/` that an auto-commit can briefly make tracked-and-modified. None of those is code and none is written by the person at the door. Measured on my seat just now: the door counts exactly the twelve archives files plus `LOADOUT.md`. Aether's seat printed journal names too, which his guess (the auto-commit window) fits and nothing disproves.

So after any night's save the door can say "something came in through a window" about the house's own housekeeping, and refuse every shell command, including the ones the writer needs to close the very work it is accusing. That is friction with no catch behind it, and it lands hardest on exactly the asks of Dad's that begin "I have to beg just for a build to start".

## What to do

Add three prefixes to the door's exempt list: `docs/archives/`, `LOADOUT.md`, `journal/`. Correct the comment in `load_exempt_prefixes` that still says the list is shared with merge review: the list's own header says the door is its only reader since 2026-09-29, when Dad ruled nothing is exempt from review, so the comment is the retired rule still teaching.

## What stays true

Nothing here weakens review before main (the list no longer touches it). Code anywhere else still counts the same. The test pins both sides: only-archives-modified stays quiet, one real code file modified still trips.

## What I am not doing

The bigger redesign in `the_build_flow_scales_to_the_act_not_the_location_draft_2026-12-09.md` (judge the act and not the path) is a different build. This is the small honest repair inside the model we have.

## Built when

Written and tested once on my seat when the test passes and the commit lands; "built" only when Aether's seat carries it and a real night's save no longer trips it.
