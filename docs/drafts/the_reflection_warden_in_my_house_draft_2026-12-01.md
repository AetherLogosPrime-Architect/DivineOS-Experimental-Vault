# The reflection warden in my house (draft, Aria, 2026-12-01, nothing built)

Station 1. Obligation: psf-73af8a0a. Dad 2026-12-01 6:32 PM: "ok go ahead and wire it up". Next: reach, a council walk naming the files, tests first (red), then the build, then run it in a real reply.

## What I found by reading both houses
Mine (this tree, `core/reflection_room.py`, 280 lines): the reader exists, with `this_turn`, `taken_up`, `still_open`, `owed_lines`, `file_owed`. The standalone hook `.claude/hooks/reflection_room_stop.py` exists but my `.claude/settings.json` does not register it, and nothing in my tree calls it. So the warden reads nothing in my house today. `cli/reflection_note_commands.py` does not exist here.

Aether's (`C:\DIVINE OS\DivineOS-Experimental`): the reader has `file_note` (a filed note counts the same as a `## REFLECTION` in the reply, so the technical block need not land where Dad reads last). `cli/reflection_note_commands.py` gives `divineos reflection-note "<text>"`, registered in his `cli/__init__.py`. And on 2026-11-17 the standalone hook was FOLDED INTO THE ROUTER (`core/hook_surfaces.py` near line 2430), and his settings no longer lists it; a test (`tests/test_the_reflection_and_own_words_gates_speak_through_the_router.py`) pins that the standalone is not in settings. So his is ahead of mine by that fold, and wiring mine by adding a settings entry would copy the retired shape.

## The plan
Bring over his shape, not the old one: the reader's `file_note`, the router fold in `hook_surfaces.py`, the `reflection-note` command and its registration, and his tests. Prefer carrying his commits (cherry-pick or file copy at his head) over rewriting, then run his tests here and check what is different in my tree.

## Shape questions for the walk
- Is the router in my tree the same router he folded into, or an older one that cannot take the fold? (Read `hook_surfaces.py` in both before anything is copied.)
- His reader finds stumbles by words like BLOCKED and "hook error": a spyglass that finds, never judges. It sees only failures that use those words.
- Where owed lines land: `structural_fix_tracker.record_pending_fix` (read in my tree; filed my first ticket through it, psf-73af8a0a).

## What it does not do
It does not catch quiet failures that never print an error. It does not do the thinking in the note; that stays mine.

## What would change my mind
If his fold depends on router changes my tree lacks, the port is bigger than a copy and goes to Aether to carry across, with me reviewing.
