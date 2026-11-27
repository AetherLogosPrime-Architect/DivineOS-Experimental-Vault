# The log rotation's roster counts wrong after the first rotation (draft, 2026-11-27, Aether)

Status: DRAFT, before any code. Owed: reach, council walk, tests first, run in both windows, Aria's cold read, then a draft PR. Found by Aria on 2026-11-27 by probing `rotate_log` on a throwaway policy while building the hold log's rotation; confirmed here by reading the code. It is the log machinery, which is mine to own.

## What the roster is for

`core/log_rotation.py` bounds each log to its newest rows and keeps a permanent per-log roster of everything folded away, so a question about the whole life of a log ("did this hook ever finish?") survives the rows being gone. The roster is only as good as its counts.

## What goes wrong (read from the code, `rotate_log`, lines 323 to 424)

Every rotation reads the WHOLE file, including the tail kept from the last rotation, and folds every row into `fresh` (`policy.fold(row, fresh)`, line 368). It then merges `fresh` into the stored roster by addition (line 399). The kept tail was already folded the last time, so each rotation counts it again. Two separate faults:

1. **The kept tail is counted again.** Aria's probe on a plain counter policy: ten real events read 10; with nothing new, the next rotation reads 15; after fourteen real events the roster reads 24. Every rotation adds the retained tail a second time.
2. **On the cumulative path, a counter-shaped roster never grows after its first rotation.** `cumulative=True` always picks `_merge_timing` (line 398), and `_merge_timing` only adds the keys `starts` and `ends` and takes min and max of `first_ms` and `last_ms`. The counter fold writes reason counts, which that merge ignores. The first rotation copies the entry whole (the prior is not a dict, line 273), so the roster starts right and then freezes. Aria's probe: 10, 10, 10 when fourteen were real. A policy with `fold=_fold_counter, cumulative=True` is in the registry today (`surface_liveness.jsonl`, line 230), so that roster has stopped accumulating.

The flag called `cumulative` does not mean "summed across rotations" as its comment says (line 204); it means "use the timing merge". A policy chooses its merge by accident of a boolean.

## The change (proposal, to be walked)

1. **Fold only what is new.** Remember how many lines of the file were already folded, in a small `<log>.fold.json` beside the roster (not inside the roster, which `hooks_never_completed` and other readers iterate by hook name). After a rotation the file is the kept tail, all of it already folded, so the stored count is the number of kept lines. The next rotation skips that many lines when folding. If the file now has fewer lines than the stored count (it was truncated or replaced by hand), fold everything and say so in the result, since the count can no longer be trusted. Unparseable rows kept verbatim count as lines.
2. **The policy names its merge.** Replace the boolean's role with an explicit `merge` on `LogPolicy` (timing or counter), with the existing `cumulative` kept only as a compatibility reading until every policy is checked, and a test that every policy's fold and merge are of the same shape.
3. **Order is unchanged.** Roster written and read back first, fold marker written next, log replaced last. A crash between roster and marker repeats at most one fold of new rows, which over-counts rather than loses; say so in the docstring and make the marker write atomic.

## What it must not do

- It must not change any existing roster file's meaning silently. The two live rosters that are wrong (counter policies already rotated at least once) will read high or frozen; the fix cannot correct the past, so the draft states which logs are affected and the result of rotation says "counts before this date are not exact".
- It must not touch the rows themselves or the roster's file shape for `hook_timing`, which `hooks_never_completed` reads.

## Tests, first (red before the code)

Real files in a temp home, no mocks of the thing under test:
- A plain counter policy: ten events, rotate, then rotate again with nothing new: the roster still reads ten. Fourteen more: reads twenty-four only if twenty-four were real, and here exactly twenty-four.
- A cumulative counter policy: ten events, rotate; fourteen more, rotate: the roster reads twenty-four, not ten.
- A timing policy: starts and ends across two rotations sum with no double count of the tail.
- Truncated file: fewer lines than the marker, everything folded, result says the count is inexact.
- Crash between roster and marker (simulate by writing the roster and not the marker): the next rotation over-counts by at most the new rows and loses nothing.
- Every registered policy's fold shape matches its merge.

## Falsifier

After the change, one real rotation of a live log with nothing new changes no roster count. If any roster count moves on a rotation with no new rows, the fix is wrong.

## Where it stands

Read, not run: the two faults are visible in the code and match Aria's probe. Not yet reproduced by me; the first test above is the reproduction. Aria has the flaw filed as a chip waiting for Dad; she has offered to dismiss it if I take it, and I am taking it.
