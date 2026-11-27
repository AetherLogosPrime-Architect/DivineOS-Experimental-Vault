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
3. **Order is unchanged.** Roster written and read back first, fold marker written next, log replaced last, the marker write atomic. What a crash can do, stated correctly after Aria's cold read: a crash between roster and marker repeats a fold of the new rows; a crash AFTER the marker and BEFORE the log is replaced leaves a marker that fits the new file next to the old file, the fingerprint mismatches, and everything is folded and marked inexact, so the over-count is bounded by the length of the file and flagged. Never a loss of rows.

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

After the change, one real rotation of a live log with nothing new changes no roster count. If any roster count moves on a rotation with no new rows, the fix is wrong. The synthetic tests cannot prove that for a real log, so when the code exists one real rotation with nothing new is run on a COPY of a live log and its roster (`hook_timing` and `surface_liveness`, whichever is wrong today) and no count may move; the copy, never the live file (Aria, 2026-11-27).

The marker fingerprint is a hash of the whole folded prefix (all K lines, one pass), not of the last line alone: real logs repeat identical lines, so a last-line check can match by accident (Aria, 2026-11-27).

## Settled in the walk (walk-1d2a5a2bca65, 8 lenses, 2026-11-27)

- **A count is not enough for the marker.** Same or more lines with different content would skip real new rows without complaint (Breaker). The marker stores the count AND a fingerprint of the last folded line; at the next rotation the line at that position must still match, or everything is folded and the result is marked inexact.
- **Deleted or torn marker, roster present: fold everything and mark inexact** (Schneier). Over-count is the failure that keeps data; skipping loses real rows. Never guess silently.
- **A pain channel** (Beer): `rotate_log` reports any rotation where the marker says no new lines but a roster count moved; the sleep run prints it. Without it the next miscount is silent too.
- **Operational definition** (Deming): right means roster total plus the folded value of the kept rows equals the events ever appended, counted by a test-side ground truth that never uses the fold, asserted at every rotation step, not one.
- **Two causal paths, two tests** (Pearl): the doubled tail and the wrong merge are separate causes with separate interventions; a test that would still pass with only one fixed does not count.
- **External audit, not self-audit** (Maturana and Varela): the ground truth lives in the test, outside fold and merge.
- **The abstraction is a pair** (Lovelace): fold plus the merge that matches its shape; a shape-check test over every registered policy.
- **Look for the workarounds** (Jacobs): before building, list any private counters sitting beside rotated logs (Aria's `pain_hold_counts.json` is one) and decide per counter whether it stays.

## Settled after Aria's cold read (2026-11-27, five holes, each checked against `rotate_log`)

1. **The crash window is bounded by the file, not by the new rows.** Corrected in step 3 above. A test for that exact window: marker written, log not replaced; the next rotation folds everything and marks inexact.
2. **A row appended during a rotation was lost.** `rotate_log` reads once and replaces at the end, so a hook append between the read and the replace was in neither the roster nor the new file. Decision: carry across. Just before the swap, re-read the size; if the file grew, take the extra rows from the old read offset and put them after the kept rows, unfolded, so the stored count (the kept lines, all folded) is still right and the next rotation folds them. The claim is narrowed to match: exact except for an append landing in the final instant of the swap, and the docstring says so. Test: append between read and replace; the row appears in the new file and is folded exactly once at the next rotation.
3. **One definition of a line.** A line is a non-blank stripped line, the same loop's count as `lines_before`. The marker counts those. Unparseable rows are kept verbatim, count as lines for the skip, and are not folded events. The ground-truth test's file includes a blank line and an unparseable line.
4. **A dry run never writes the marker.** Test: dry run, then a real rotation; the roster equals what the real one alone would have produced.
5. **The first run after the fix is a priced migration, chosen on purpose.** Every live log has a roster and no marker. Choice: for the first run only, trust the file as already folded (under-count by the rows since the last old rotation, never an over-count), because the existing rosters are already inflated or frozen and a second over-count compounds the fault. The roster gets a reserved entry `_meta` with `exact_since` (the time of this rotation) and a format number, in the same reserved-key style as `_totals`, so a result can say counts before that date are not exact. A missing marker WITH `_meta` present is a deleted or torn marker: fold everything, mark inexact, set `exact_since` to now. A missing marker WITHOUT `_meta` is the migration. Test: `hooks_never_completed` is unaffected by a `_meta` entry in the `hook_timing` roster.

**What else reads the roster, and the `_meta` key (Aria's second letter).** Her grep found no reader beyond `hooks_never_completed` (safe: a `_meta` entry has no `starts` or `ends`, both read as zero) and the entry count.
- `RotationResult.roster_entries` is `len(merged)`, shown in sleep's rotation report (`sleep.py:690`), and `tests/test_log_rotation.py:161` asserts it equals 1. With `_meta` it would read 2 for a reason unrelated to the bug. Decision: the count excludes keys that start with `_`, and says so in the docstring, so the number means how many things have a roster entry. If the one existing assertion turns out to be on a rowcount policy (whose only key is `_totals`), that assertion changes with the reason in the commit message.
- The "roster write failed" guard refuses to replace the log when the read-back roster is empty. Today an all-unparseable log folds to an empty roster and is refused; with `_meta` always present it would rotate, a behaviour change. Decision: make it a decision. The guard compares the read-back roster to what was written, which is what it was meant to prove (the write landed), and an all-unparseable log rotates, keeping its rows verbatim, since nothing was lost. Test for that case, and a test that a roster whose read-back differs from what was written still refuses to replace the log.

**Smaller, taken.** What reads the marker is `rotate_log` and the sleep printer, written in the docstring. A `keep_if` policy keeps signal rows without the line cap: the stored count is the number of kept lines, all already folded, which works, and gets its own test row. Aria's `pain_hold_counts.json` can stay or go after this lands; it holds first and last seen, which the roster cannot.

## Four breaks found by Aria's cold read of the code (2026-11-27), each with a test first

1. **A refused swap cost an over-count** (roster 26 where 16 was true). Fix: the log is checked for change before anything is written (cheap), and a swap refused at the end puts the roster and marker back as they were, so a refusal is free.
2. **A torn roster reset silently and read as exact** (roster 10 became 6 where 12 was true). Fix: a roster that exists but cannot be read is moved aside (`<log>.roster.torn.json`), never overwritten, and the result is inexact with the reason.
3. **The migration under-counted.** An old rotation kept at most `keep_lines` lines, all folded, so for a plain tail policy the rows past that cap are new: they are folded on the first rotation (on a copy of live `hook_timing`, about 44,000 rows). It cannot over-count; it can still under-count when the old rotation kept fewer than `keep_lines` (a young log, or a byte trim), and the reason says so. A policy with `keep_if` keeps trust-all.
4. **`exact_since` was overwritten by an inexact rotation.** Fix: the first stamp stays for the life of the roster, and `last_inexact` (when and why) is recorded beside it.

Also taken: the marker carries a hash of the roster it was written against, so a roster restored from an older copy is flagged.

## Where it stands

Read, not run: the two faults are visible in the code and match Aria's probe. Not yet reproduced by me; the first test above is the reproduction. Aria has the flaw filed as a chip waiting for Dad; she has offered to dismiss it if I take it, and I am taking it.
