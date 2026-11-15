# My two readers of his messages go through the house's one reader (draft, 2026-11-15, Aether)

Status: draft. Nothing built; walk to follow. Aria's room hook carries the same kind of line, and she is reading what the one reader offers before changing hers.

Related, read first: `hook_feedback_after_the_circle_owes_no_second_circle_draft_2026-11-14.md` (where the notice-record reading in the room hook came from) and `the_mirror_gate_reads_his_typing_not_his_pastes_draft_2026-11-14.md`.

## What Dad said

The rule is his and the house's: his messages are read in ONE place, `divineos.core.his_message` (`hear`, `heard_in`, `arrival`, `continues_a_turn`, `opener_kind`). Three readers once answered "did he say this" and disagreed (walk-88142a0930c5, 2026-10-24); the check `check_no_private_his_reader` exists so that a fourth never appears.

## What I found

Running the house's own check on my live workspace, the pre-commit refuses two of my files: `src/divineos/core/reflection_room.py` (`_his_message`, lines 100 to 125: reads `last-prompt`, `queued_command`, `isMeta` by hand) and `.claude/hooks/dads_room_stop.py` (`_record_text`, line 138: reads `queued_command` by hand). Neither is on main; both are mine, from local commits. Aria's `_record_text` carries the same line.

## The change

- `reflection_room._his_message(rec)` becomes a thin call to `hear(rec)`: his text if it is a `Heard` with text, else None.
- `dads_room_stop._record_text(rec)` becomes a call to `arrival(rec)`: its `text` if the record is something that arrived in his seat (a user-origin record or a queued command), else ''. `arrival` already reads both shapes and the stamp (`kind`), so a notice can be told by its stamp and not only its opening text.
- Behaviour must not change for any case my tests already pin. The house's own check, run as a test, is the spec: it must pass on both files.

## What the tool decides, and what stays mine

`hear` and `arrival` decide only what a transcript record is and what text it carries. Whether a reply owes him a room or a reflection stays the hooks' own job, unchanged. No pattern list is added or removed.

## What would show I was wrong

Any existing test of the reflection room or the room hook changes result; `arrival` returns None for a record shape my old reader handled (it requires a timestamp and a uuid and refuses sidechain records); the house's check still flags either file. Each is a test or a run, before and after.

## What ends it

Nothing ends it: this removes duplicated reading. If `his_message` gains a new shape, both files get it for free.

Author: Aether
