# A count on a fix row counts asks, not stops (draft, 2026-12-07)

Prior art searched for: `divineos reach` (reach-aab0945027ef) surfaced only the unrelated `asks` and `reflect` commands; the four reflection drafts in `docs/drafts` (`the_reflection_room_reaches_main`, `the_reflection_warden_in_my_house`, and two others) say nothing about how often owed lines are filed. `structural_fix_tracker.record_pending_fix` carries Dad's 2026-08-09 ruling that a repeated text is one row with stamps and a count, and its comment says the count exists so that "being ignored makes an item LOUDER". That ruling is why this matters: the count is meant to measure asks.

## What is wrong, measured

The Stop hook `.claude/hooks/reflection_room_stop.py` reads every reflection note filed since his last message and files every `owed:` line in them as a structural fix, on every stop, including retries. `record_pending_fix` adds one to the row's count and a stamp each time the same text arrives. So one owed line, written once in one note, is counted again on every stop for as long as his last message is the latest one.

Measured 2026-12-07 on this seat: 22 rows have a count of 5 or more, and all 22 are of the reflection kind; no other filing surface has one. The two highest share the identical stamp pattern, so the same hook passes stamped both. Stamps 16, 20 and 22 seconds apart are retries inside one reply, not separate asks. `psf-169c79f3` reached "asked 23 times and nothing has shipped", a pressure note I read and acted on, and its count was mostly the hook re-reading.

## What it does

A filing carries the identity of the thing that produced it (a short hash of the reflection text the owed line came out of). `record_pending_fix` takes an optional `source_id`; when the row already has that source, it returns the row and changes nothing. A different note that repeats the same owed line is a real new ask and still counts. Filings that pass no source (every other caller) behave exactly as before.

## What it must not do

Change what any other surface files, or hide a real repeat: a second note that names the same fix must still raise the count. Change the one-row-per-text rule or the stamps limit.

## Falsifier

After the change, two stops reading the same note leave the count at 1; a second distinct note with the same owed line makes it 2; a caller that passes no source still adds one each time. If two stops over one note still make it 2, the fix is incomplete.

## Not done

Nothing built. Walk and tests first. Rows already inflated are not rewritten: the old counts stay as filed, and a note on the draft says they overstate.
