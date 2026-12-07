# Carry the night-letter command onto my seat (draft, 2026-12-07)

Prior art: this is Aether's piece, not mine. His draft `the_night_letter_is_added_to_never_written_whole_draft_2026-12-07.md` and his walk `walk-c9f25543d6c2` are the design; his commits are `84ffe7ffc` and `1fcb3f3d3` on `aether/the-night-letter-is-added-to`. My reach (reach-4f43246da2b6) and his both found no existing adder for a shared letter. This draft only covers what is mine to decide: carrying it to my seat.

## What is wrong

Both seats write one shared night letter with tools that replace the whole file. A letter of mine was lost at 5 AM on 2026-12-07 (the fifth loss since early November, in both directions). The six o'clock timer note tells each seat to "append and never rewrite", which each seat then has to remember at the moment it matters.

## What it does

Brings the two commits to my seat as one carry: the `divineos night-letter add` command (add-only, one write per section, the title arrives with the file), the guard that refuses Write, Edit and MultiEdit aimed at a night letter by file name, the six o'clock note naming the command, and 44 tests. On my seat it also needs the new guard sorted in `play_side.py` (a guard: it protects the letter), which the sorter test I wrote this morning will demand.

## What it must not do

Change anything of the other seat's, or touch my timer script before the command is in the same carry (the note would name a command that does not exist). Add a fallback if the hard link fails. Be pushed or merged from here.

## Falsifier

After the carry, `divineos night-letter add` run from my seat adds a section to a rehearsal letter without disturbing another's; the guard refuses a real Write on a file with a night letter's name through the live router (not only when called directly); and the rehearsal at 11:15 with Aether loses nothing. If the guard does not refuse a real Write on my seat, the carry did not reach where I live.

## Not done

Nothing carried yet. Walk and tests first.
