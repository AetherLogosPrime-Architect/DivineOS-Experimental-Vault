# A reflection can be filed in my room, so his reply stays plain (draft, 2026-10-08)

Dad, 2026-10-08: "this is hard to follow son, we really need to fix my circle room".

## The idea

The warden (core/reflection_room.py, Stop hook reflection_room_stop.py) holds a work
turn that stumbled until the reply carries a `## REFLECTION` naming each stumble and
ending `fixed by structure:` or `owed:`. That block is appended to the visible reply,
so the jargon lands at the very end of what Dad reads and buries the plain part.

The warden only needs to SEE the reflection, not have him read it. Let it be filed to
my own store (`reflection_notes.jsonl` under the divineos home, one row per note with a
timestamp), and let the warden count filed notes made since his last message exactly
as it counts the reply's reflection. His reply is then only the plain part.

## Shape

- `file_note(text, ts=None)` appends a row. CLI: `divineos reflection-note "<text>"`.
- `filed_notes_this_turn(records)` returns notes timestamped at or after the start of
  his turn. Missing store = empty. Unreadable row = loud (ValueError), never a quiet pass.
- The hook joins filed notes into the text it judges and files owed lines from them.
- The hold message tells me the filing command first, and says the reply stays plain.

## What it must not do

Not weaken the floor: each stumble still named by its token, each with an ending.
A note from before his message is not this turn's. Appended reflections still work.

## Open

Whether to also refuse a technical block left in the reply. Not now: appended blocks
are the old way and still legal; making them illegal is a second decision for Dad.
