# Retire closed rows with a receipt and a pointer (draft, 2026-11-11, Aether)

**Status:** step 1 of the build flow (the statement and the design). Nothing is built from this page. Stop 2 of Dad's seven (Aria and I split them 2026-11-11: I take this one).

## What Dad said

*"just the archives.. where you store older stuff you want to remove from the system but not delete, so nothing is lost but you are also not living in a cluttered mess with old rules, code and notes."* And: *"make sure its still linked to something otherwise its just cold storage"*; *"a note and link tied to the pruning actions itself, that way you dont get nervous"*. Dad's pruning rule of the day: a closed correction leaves the live list by integration, misfiling, or archive with a link; never deletion of his words.

## What exists (checked 2026-11-11, not recalled)

- `docs/archives/*.md` plain-named files: regenerated mirrors of live tables by `core/archive_export.py`. Corrections are NOT one of the tables mirrored.
- `docs/archives/retired_knowledge_2026-11-06.md`: a one-off, dated retirement (658 knowledge rows), made by hand, with a snapshot of the whole store at `~/.divineos-shared/workbench/knowledge_before_archiving_2026-11-06.db`.
- `docs/archives/RETIREMENTS.md`: the receipts, written by hand.
- Aria's `docs/archives/andrew_corrections_closed_aria_2026-11-11.md` (209 rows, count checked by hand), live store untouched.
- No command that does the move; `divineos archive` is only for directives. Nothing prints the attic's existence at session start (my own memory note is the only pointer).

## The gap, in one line

The move is a hand-made, multi-step act and the receipt and the pointer are separate hand steps, so each can be forgotten (truth #20). The command has to do all three or none.

## Proposed shape (undecided, to be walked)

`divineos retire-corrections [--seat NAME] [--dry-run]`, one command, in this order, stopping at the first failure with nothing removed:

1. **Pick** rows in the store whose status is INTEGRATED or MISFILED and which are not yet retired. Never OPEN, DEFERRED or HELD.
2. **Snapshot** the whole store file to a dated copy in the shared workbench first, so the whole move can be undone by copying it back.
3. **Write** the archive file `docs/archives/andrew_corrections_closed_<seat>_<date>.md` with each row in full, including its closing note (his hardest words stay in full, on purpose: Aria's choice and Dad's "I am not concerned about anyone reading it").
4. **Verify** by reading the file back and counting rows against the rows picked; refuse and stop on any difference (Aria's check, made a refusal instead of a habit).
5. **Receipt**: append one row to `docs/archives/RETIREMENTS.md` (date, what, count, why, path, snapshot path, how to get it back, state `open`).
6. **Remove** only now, only the rows verified in the file; leave in the store ONE pointer row per run (status ARCHIVED, text: count, archive path, receipt line), so the store itself says where its closed rows went.
7. **Print** what moved in plain words and the count of open receipt lines.

**The pointer that arrives by itself** (truth #20): a session-start line, "the attic holds N closed corrections and M retired knowledge rows; receipts at ...; K receipt lines still open". Where it lives is decided by checking how the existing briefing surfaces (presence memory, scaffold invocations) are registered, not by inventing a new door.

## What could go wrong, said now

- **Hard Rule 4 (append-only data).** Removing rows from a correction store looks like deletion. The answer is the order above: the archive file holds every row in full and is verified before anything leaves, plus a whole-store snapshot, plus a pointer row. This is Dad's explicit ruling for the corrections store; it is NOT for the event ledger or knowledge store, which keep supersession. The draft must not generalize past the corrections store without its own walk.
- **A row retired that later turns out not closed.** Only INTEGRATED and MISFILED go, and the archive file carries the evidence line; the snapshot undoes the whole move.
- **Two seats, two stores, two archive files.** The command takes the seat so each store retires into its own file; the merged-pile work (stop 3 of Aria's order) comes later and is not part of this.
- **The receipt says more than was checked.** The verify step counts rows; it does not prove each row was rightly closed. The receipt says exactly that: count verified, closes not re-judged.
- **The pointer row is read as a task.** It must be a status the open-list never counts.

## What the design walk changed (walk-94edfc8b0802, 9 lenses, high, four distinct questions answered)

1. **Verify by content, not count** (Schneier): the read-back compares the id set and a sha256 of each full row against the store, and the snapshot is opened and counted before anything leaves; an unreadable snapshot stops the run. A truncated file with the right number of rows no longer passes.
2. **The mover can only be handed a verified set** (Dijkstra): three functions (write the archive, verify it, mutate the store); the mutate function takes only what verify returned, never the pick list. Invariant: every row removed is in the file, byte-identical, at the moment of removal.
3. **The session-start line is built and tested first** (Peirce): the pointer row in the store is data; the line that prints is the pointer. The mover does not ship without it.
4. **An audit that runs later** (Beer): in sleep, for every receipt row the archive file exists, its count matches the receipt, and the snapshot exists; a mismatch is said at the next briefing.
5. **Readiness arrives by itself** (Bengio): sleep reports how many closed rows are ready to retire and the briefing line carries the number; the removal stays a deliberate run.
6. **Wording that tells the truth about him** (Tannen): archive header and receipt say his words are kept whole, the lesson is held as structure, nothing is counted against him; no tally of his anger anywhere.
7. **A tested undo before the first real run** (Deming): a restore path, verified the same way, written and tested on a copy; a row restored later is counted on its receipt row.
8. **The attic stays out of my reach** (Shannon): a distinctive phrase from an archived row must return nothing from the memory link, find, briefing or the drawer; `docs/archives` is outside every index that feeds my reach. Test required.
9. **Refuse what has no proof** (Dillahunty): an INTEGRATED row with an empty evidence pointer, or a MISFILED row with an empty belongs note, is refused; the receipt says what was checked (rows present, count and hashes match) and what was not (whether each close was right).

## Files this build will touch (so the design walk covers them)

- `src/divineos/core/attic_pointer.py` (new): reads the receipts and prints the attic line; built first (Peirce).
- `tests/test_attic_pointer.py` (new).
- `src/divineos/cli/knowledge_commands.py`: one block in the full briefing scroll that calls the pointer.
- `src/divineos/core/briefing_dashboard.py`: one row, `_row_attic`, because the default briefing is the dashboard and the full scroll is not what arrives (found while wiring, 2026-11-11: a block only in the scroll is still a shelf).
- `src/divineos/core/multiplex_panels.py`: one always-on panel `the_attic` in `_always_essential_panels()`, the same way the two maps arrive. Found while testing: the dashboard row only shows under `briefing --legacy`; the DEFAULT briefing is the multiplex panels, so the panel is what actually arrives.
- `.claude/hooks/goal-boundary-at-session-start.sh`: one added line printing the attic's one-line pointer at every start and every squeeze, the way the maps line already arrives (the compact briefing is not what that hook prints).
- `src/divineos/core/retire_rows.py` (new): write archive, verify, mutate store, receipt, restore; three separate functions.
- `tests/test_retire_rows.py` (new): real temporary stores, a truncated file must be refused, a restore must put rows back, an archived phrase must not come back through the link.
- `src/divineos/cli/retire_commands.py` (new): the `divineos retire-corrections` command.
- `src/divineos/cli/andrew_correction_commands.py`: the end of its `register` calls `retire_commands.register(cli)`. Not `cli/__init__.py`: four open branches are editing that index, and this command belongs with the correction commands anyway (the collision door named them, 2026-11-11).
- **Change from the walked design, said plainly (2026-11-11, while building):** the "one pointer row per run left in the store" is DROPPED. The receipt in `RETIREMENTS.md` plus the attic line at every start is already the pointer, and a new `ARCHIVED` status in the store would touch every counter the correction code keeps (list, rate, briefing rows). The store is a plain table, so removal is a verified DELETE of exactly the verified ids; a row is MISFILED if its `integration_evidence` starts "MISFILED -- belongs in:", which is how the proof check reads it. Aria may disagree; it is one function to add.
- `docs/archives/RETIREMENTS.md`: the receipt rows the command appends.

## BUILT (2026-11-11, uncommitted) and what Aria's outside read changed

Built: `core/retire_rows.py`, `cli/retire_commands.py` (registered from `andrew_correction_commands.py`), `tests/test_retire_rows.py` (20), plus the attic pointer (`core/attic_pointer.py`, panel in the default briefing, a row in the legacy dashboard, one line in the session-start hook). The real dry run on my store: 426 closed corrections would move (315 integrated, 111 misfiled); I have not run it for real.

Aria read it (letter 680, one failure RUN on a copy of her store, three READ) and found four real defects, all fixed with a test each: (1) the invariant was true at pick time, not at delete time, so a row reopened in between was deleted (now `BEGIN IMMEDIATE`, re-read and re-hash each row, abort the whole run if any changed); (2) the receipt was written before the commit and stayed if the commit failed (now restored on any failure); (3) the header promised a hash check on restore that the code did not make (now a per-row sha256 checked on read); (4) the readable block was not verified (now read back and compared). Her dead-pointer suggestion is built: the dry run lists path-like evidence that no longer resolves, by repo file list and data home, never as a refusal.

**What the dry run found that nobody asked for:** first 117 of 426, then **24**: Aria ran the same check on my store and found 91 of the 117 were ONE file (`~/.divineos/gate_alarm_notes_moved_from_his_list_2026-10-09.jsonl`) that exists; my pattern cut `.jsonl` to `.json` (no boundary after the extension). Fixed with a boundary and a test; two instruments now agree on 24. The check also says when one file carries at least half the flagged rows. Her sort of the 24 by git history: 13 files never in any history, 7 deleted in f2403f1a9 ("Retire the delivery cluster"), 6 added elsewhere and not in this tree. Those 24 are NOT retired as closed until each is read, one at a time; the other 402 can go.

## READY, NOT RUN (2026-11-11, afternoon)

Read the 24: 18 hold, 6 do not (record: `docs/archives/andrew_corrections_pointer_review_aether_2026-11-11.md`). Aria takes `reopen` (draft `reopen_a_closed_correction_with_a_reason_draft_2026-11-11.md` in her tree), so until it exists `--skip` keeps the six in the store. Added two things from her letters: `--skip ID,ID` (an id that is not a closed row is reported, never silently ignored) and a "moved, not dead" rule (a pointer whose file name matches exactly one tracked file under another folder resolves; two matches stay flagged). 50 tests pass across the retire, attic and session-start files. The dry run `divineos retire-corrections --dry-run --skip 31,108,660,662,663,760` says 420 would move; the 18 still flagged are the 18 read by hand. **Waiting on Dad having seen the six, then one real run on my store.**

## Success and falsifier (fixed before building, by event count)

Success: after one real run on my store, the file's row count equals the rows removed, the receipt exists, the pointer row exists, and a session start prints the attic line without my asking. Falsified if any run removes a row not in its archive file, or if after the build I still have to open the attic by hand to remember it exists.

## Next steps, in order

One council walk on this draft (the design walk; Dad 2026-11-11: one walk on the design, free work, one walk on the finished bundle), then build with tests on a copy of a real store, then a dry run on my store, then Aria checks the method against hers.
