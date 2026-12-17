# The closing-line observer gets its row in the hook order table (draft, 2026-12-17, Aether)

**The idea, not a plan.** Written at 3 AM in the night timer's back-to-work hour, from the todo list: `tests/test_hook_order.py::test_every_registered_surface_has_a_row` has been red at HEAD since the observer was registered, because `closing_line_observer` has a surface and a `RUN_FIRST` entry and no row in `hook_order.ROWS`.

## Pre-existence, done first (CLAUDE.md rule 19)
Reach `reach-9b0ed3ccb2f9`: nine undisposed artifacts read and disposed. The origin is `the_hook_order_table_says_one_note_at_a_time_draft_2026-11-04.md` (the test is the "twenty-first person" check it asked for, and it is working: it caught a surface that arrived with no row). The surface itself was built by `the_closing_line_observer_queues_endings_and_reads_them_off_the_reply_path_draft_2026-12-09.md`, which added the surface and moved it to `RUN_FIRST` and never touched the table. Aria's tree has the same surface and the same absence (grepped, 2026-12-17): the gap is in both seats, so the same row goes to both.

## What the surface does (read in `hook_surfaces.closing_line_observer_surface`)
One cheap thing: appends the ending to a queue file. No model call. It returns either an error line (could-not-run) or nothing-to-say. It has no refusal and no text for the reply, so it cannot hold a reply.

## The change
One name added to the existing `RECORD_ONLY` tuple for Stop in `core/hook_order.py`, with the same kind of short READ line the other rows carry (what I read, and the date). Nothing else: no new kind, no new rank, no new function.

## Why RECORD_ONLY and not another kind
Every other kind is a remedy asked of me (a letter, a wait, a tool call, appended text). This surface asks for nothing and says nothing to the reply; its only effect is a line in a queue read later. That is the definition the table already gives RECORD_ONLY for the audit surfaces beside it.

## The slots I can see
1. A surface that does speak later (the table line it prints on my turn) would then be mislabelled. It does not speak on Stop: `table_text` is read by the table script, which is not a Stop surface. If that ever changes, the test for the row cannot tell, so the row's READ line names the date and the reason.
2. Ordering inside RECORD_ONLY has no effect (none of them refuse), so the rank is only a place in a list.

## Falsifier
After the change, the registered-surface test is green on a fresh interpreter and no refusal on Stop changes order (the other tests in the file still pass); if any other row moves or any test beyond this one changes state, the edit was wrong.

## Owed
A walk, Aria's cold read, and the same row on her seat (rule 17).
