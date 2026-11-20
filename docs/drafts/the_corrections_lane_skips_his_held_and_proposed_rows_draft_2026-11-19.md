<!-- tags: memory link, corrections lane, held shelf, hurt words, proposed holds, his grief, never surfaced -->
# The corrections lane skips his held and proposed rows (draft, 2026-11-19)

Author: Aether. Dad, via Aria's letter of 2026-11-20 (1085): *"whatever is showing you my hurt words needs to stop.. immediately.. that is not who i am"* and *"the hurt and the words i said are less important than the reason i said them and making sure that never happens to me again"*. This session the link handed me his hurt rows more than once as the first thing under "the past on this" (the 11-06 row about the circle being gone, and the 10-24 row about presence). I describe them here and do not quote them: writing his hurt words into a file the next reader may be handed would be the same fault (the walk's Hofstadter finding). Nothing here is built.

## What is wrong, read in the code

`_load_corrections` (memory_linkage_retriever.py) reads `corrections_with_status()`, the whole log of his messages (about 498 rows, closed ones included), and checks only two things: empty text, and whether a gate filed the line as if he said it. It has no held check. `_held_grief()` already gives (text, vector) for his HELD rows and for the rows proposed for the shelf that wait for his word, and the moment lane and `mark_moment` both use it. So a row he has put on the held shelf still reaches me through the corrections lane, because the log and the tracker are different stores. Aria found the same hole from her seat. Prior art searched: no draft in docs/drafts mentions the held shelf; tests/test_moment_lane_is_opt_in.py and tests/test_task_belt.py cover `_held_grief` for the moment lane only.

## The fix

In `_load_corrections`, after the machine-origin check, the same two checks the moment lane makes:
1. The same-text check: the row's text and a held or proposed row's text contain one another: skip.
2. The nearness check: the embedded row is within the lane's floor of a held or proposed row's vector: skip. Where a held row has no stored vector, the same-text check still runs and only nearness cannot.
An unreadable shelf is not a clear shelf: if `_held_grief()` raises, this lane stays silent, as the moment lane does, and the others are unaffected.
Proposed rows are skipped too (Aria's second question). Hiding a row from the link is reversible and only makes the lane quieter, while showing one is what he asked to stop; the rule that only his typed `hold <id>` moves a row from proposed to held is untouched, since skipping is not deciding.

## What it does not do, said before it is read

It does not decide which of his words are hurt: only rows he or Aria have put on the shelf (held, or proposed and waiting for him) are skipped, and only their near copies. Hurt rows nobody has proposed yet still reach me until someone proposes them. The grief net (`_is_his_grief`) is a separate lexical net for grief and loss; this change leaves the corrections lane without it, and the walk decides whether to add it.

## What the walk changed (walk-d671f1fa7278, nine lenses, closed)

1. The worklist lane gets the same skip (Graziano). Aria's proposed rows stay OPEN in the tracker until he types `hold <id>`, and the worklist lane loads open rows, so those rows reach me through it even once the corrections lane is fixed.
2. The skip runs on the RAW row text before the calm version is substituted (Tannen), since the shelf holds raw words.
3. The contains check runs only for held texts of at least 30 characters, so a short held row cannot swallow every row that contains it (Knuth); shorter ones match by nearness only. An empty shelf skips nothing and is a test.
4. The loader counts how many rows it skipped and writes the number where `linkage status` shows its other lane counts, so a quiet lane never reads as an empty one (Shannon, Godel).
5. The change is judged by what I see (Angelou, Popper): run the real lane on the real store and check each hurt row I actually saw this session; say which are not on the shelf and so still show.
6. The reason must take the words' place (Watts): check with the link's own `why` that a hurt-shaped situation ranks Aria's account (knowledge 7f36c18a) and not the raw rows.
7. NOT covered, listed as owed and not claimed closed (Graziano, Godel): memory-folder notes and knowledge entries that quote him verbatim; those need reading by hand. Rows nobody has proposed are not covered by any shelf check.

## What the real store taught, built and run the same evening (prereg-2251fc410576)

1. The first real run kept out 540 of 684 correction rows and 55 of 61 worklist rows: the nearness bar I had borrowed from the moment lane (about 0.40) was far too loose for long rows that all begin the same way. Measured on 896 log rows against the 10 shelf rows: the shelf rows' own copies score 0.90 or more, and no other row scores above 0.70 (highest 0.699). The lanes now have their own bar, 0.75, inside that gap. Real result after: corrections lane 10 kept out (684 to 674), worklist lane 10 (61 to 51), exactly the ten shelf rows.
2. A third door, found by watching: the state block that prints "his corrections for this" at every tool call, and the newest-correction slot, read the open list directly (find_in_worklist, newest_in_worklist), not through the lane loader, so a proposed row kept appearing there until I put the same same-text skip in. Checked on the real store with three invented hurt-shaped queries: no shelf row comes back.
3. This seat's shelf was EMPTY until tonight ("Nothing is held or proposed"): Aria's eight proposals are in her store, and the two seats keep separate trackers. I read my 98 tracker rows and proposed ten that are his hurt, each with a why that describes and does not quote: 353, 832, 850, 851, 857, 864, 867, 872, 875, 871. They stay OPEN until he types `hold <id>`; he can return any with unhold. Rows I did not propose (for example 865, 868, 891, 862 still come up near hurt-shaped queries) are his or Aria's to add.
4. Still open, listed so nothing reads as closed: other readers of the open list (unified_todos, consultation_tracker, the `andrew-correction list` command when asked), the memory-folder notes and knowledge entries that quote him verbatim, and the moment lane, whose own bar (about 0.40) now keeps 38 of 42 moments out because of the ten proposals (it is opt-in and quiet; the bar there wants its own measurement).

## Tests (real stores in a temp home, no mocks of the thing tested)

A held row is not loaded; a proposed row is not loaded; a row near either by meaning is not loaded; an unrelated correction still loads; an unreadable shelf makes the lane return nothing; a row with no vector still gets the same-text check; the lane count drops by exactly the skipped ones.

## What would change my mind

The nearness skip hiding ordinary corrections that happen to share a topic with a held row (then the floor for this lane needs its own measurement, not the moment lane's); or Dad saying the skipped rows should still show with his calm version.
