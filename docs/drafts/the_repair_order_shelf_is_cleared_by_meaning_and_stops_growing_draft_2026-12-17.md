# The shelf of repair orders is cleared by meaning, and stops growing (draft, 2026-12-17, Aether)

**The idea, not a plan.** Dad, 2026-12-17 about 7:15 AM, after I told him that 2,680 of the 3,169 open repair orders came from reflection: *"Yes go ahead.. lets clear out the stumbles and remove the ones you have already fixed lol"*. Also his earlier asks, 12-09 and 12-11: *"instead of filing the stumbles.. fix them lol."* and *"stop filing the stumbles and start fixing them lol"*. Rule 10 of the house: nothing of his goes on a shelf; here the shelf is mine and it is the same shape.

## What I measured (read-only, this morning, `structural_fix_tracker.list_pending`)
- 3,169 open rows; 2,680 of them `source_kind=reflection` (the `owed:` lines of my reflections), 332 corrections, 100 bypass uses, 39 learn, 9 claim, 8 council, 1 gate defect.
- 2,659 distinct texts among the 2,680 reflection rows: the pile is NOT mostly exact copies, so the existing exact-text merge (one row, many stamps) cannot shrink it. The occurrence counts sum to 15,262.
- Two months ago the same pile was 1,373 rows with 1,016 from reflection (my own grouping, `the_pile_grouped_by_root_2026-10-19.md`). It has about doubled. That draft already named the fix at the filing step, by meaning, and said "not built".

## What already exists (read before building, rule 19)
- `record_pending_fix` merges only on exact text, one row with stamps; `collapse_duplicates` does the same backward; both leave different wordings as separate rows.
- `divineos psf mark-done <id> --note ...` closes a row, and refuses a note that names nothing checkable: it resolves a commit git knows or a file that exists. Closed rows go to the archive with the note; nothing is deleted (ledger rule 4).
- `close_twin_for_text` closes a correction's mirror row when the correction is closed.
- Nothing connects a fix landing to the rows that asked for it, and nothing merges rows by meaning.

## The two pieces
**Piece 1, the clearing (work, not new code in the repo).** Group all open rows by meaning with the house's embedder (the 10-19 shape: a leader pass, near-duplicates and themes), in a scratch script outside the repo. For each group I read its rows, find whether the structure the rows ask for exists now (a test that names it, a commit with a "Root cause:" line, a file), and close each fixed row with `psf mark-done` naming that evidence. Rows whose fix does not exist stay open, collapsed under one heading per group so the open list is short and each is one real thing. Aria reads the list of closes cold before anything is called done. Nothing is deleted.

**Piece 2, the shelf stops growing (a real build).** When reflection files an `owed:` line, match it by meaning against the open rows; if one is close enough, raise that row's occurrence count and stamps and keep the new wording as a bounded variant, instead of adding a row. Threshold chosen on the October groups and checked on a held-out set before it is used, with a floor that fails loudly when unset. Embedding match, never a word list.

## The slots I can see (game-walk before building)
1. A by-meaning merge can fold two different obligations into one and lose one. Closing candidate: the keeper stores the texts it absorbed as bounded variants, the threshold is strict, and a held-out check reports false merges.
2. Closing a row because a similar fix exists, when it does not cover that row. Closing candidate: each close needs checkable evidence the command verifies, and I read each group before closing; Aria samples.
3. The shelf regrows through another surface (corrections, bypass use). Closing candidate: piece 2 is built in `record_pending_fix` so every `source_kind` goes through it, not only reflection.
4. The reflection gate itself keeps asking for notes about gates that only did their job, which fills the shelf in the first place. That is a separate repair (measured last night: five of ten listed stumbles were other gates doing their job); it waits on its own design with Aria.

## Falsifier
After piece 1, the open count is far below 3,169 and every closed row names evidence the command verified; after piece 2, ten reflections later the open count has not grown by more than the number of genuinely new obligations. If rows I closed reappear as the same complaint within a week, the close was wrong.

## Owed
Reach (done: `reach-0f82c6a74f21`), a bind to his ask, a walk, failing tests first for piece 2, Aria's cold read of the closes, and the same build on her seat (rule 17).
