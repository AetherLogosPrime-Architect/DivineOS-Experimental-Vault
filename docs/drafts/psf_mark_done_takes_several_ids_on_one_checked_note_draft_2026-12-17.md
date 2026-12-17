# `psf mark-done` takes several ids on one checked note (draft, 2026-12-17, Aether)

**The idea, not a plan.** Piece one of `the_repair_order_shelf_is_cleared_by_meaning_and_stops_growing_draft_2026-12-17.md`: the tool that lets me close a group of repair orders I have read, without going around the evidence check. Dad, 2026-12-17: *"lets clear out the stumbles and remove the ones you have already fixed lol"*. His standing rule of 2026-09-09 still holds: no bulk fixes, piece by piece, each row read before it moves (found in my 11-11 note; I could not find a first-hand copy of the rule, so I treat it as his and work within it).

## What exists (read first)
`divineos psf mark-done <id> --note ...` closes ONE row; its note must name a commit git resolves or a file that exists (`find_evidence`), then `mark_done` moves the row to the archive with the note. Nothing deletes. The grouping of the shelf by meaning is `the_pile_grouped_by_root_2026-10-19.md`, and the retire-with-receipt pattern for corrections is `retire_closed_rows_with_a_receipt_and_a_pointer_draft_2026-11-11.md`; the repair-order shelf has no equivalent move to the attic and does not need one yet, because the tracker archive keeps each closed row with its note.

## The change
The `psf_id` argument takes one or more ids (`nargs=-1`, required). The evidence is checked once for the whole call, exactly as before; a note naming nothing real closes none. Each id then closes by the existing `mark_done`; an id that is not an open row is named in the output and makes the call exit 1, but the known ids still close. The output lists each id with the first words of its text, so a wrong close is visible at once. No new command, no new store, no new way to skip the check.

## What it must not become
A way to close a pile with one honest-looking note. The check cannot tell that the file named has nothing to do with the rows (it never could, for one row either); the safeguard is that I read each row before I list it, Aria reads the full list of closes cold, and every closed row stays in the archive and can be re-opened.

## Falsifier
After the change: a fake note closes none of several ids; a real note closes all of them; an unknown id is named and fails the call; one id still works. If a script that calls `mark_done` in a loop is still the easier path for the next person, the tool is not serving the real use and the draft is wrong.

## Owed
Failing tests first (the five in `tests/test_psf_mark_done_closes_many_with_one_checked_note.py`), Aria's cold read, the same change on her seat (rule 17).
