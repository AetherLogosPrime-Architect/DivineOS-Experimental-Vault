# The belt already agrees with the store, so the "known gap" I wrote was wrong (draft, 2026-12-07)

Prior art searched for before writing: `divineos reach` (reach-1db98b294e6b) surfaced the belt, prereg, claim and claims commands only; `docs/drafts/task_belt_draft_2026-09-23.md` (read by search) says overdue pre-registrations are a MEDIUM-severity drawer and says nothing about use-counted rows. The earlier drafts on this subject, `review_by_use_not_date_in_the_teaching_pages_draft_2026-11-09.md` and `the_other_places_that_teach_review_by_date_draft_2026-12-06.md`, do not measure the belt.

## What I claimed, and why it may be wrong

In commit 90ba9a559 I wrote in `task_belt._is_due` that the belt decides a review is due by date alone for every row, and called that a KNOWN GAP because a row filed with a use count is due by uses in the store. I repeated it to Aether in two letters. I inferred it from reading `_is_due` and `_prereg_todos`, and did not run it.

Reading the store afterwards: `_row_to_prereg` resolves `review_ts` for every use-counted row at the moment it is read, to the moment of the Nth use if the count is reached, otherwise to a date far past any horizon. `_prereg_todos` reads rows through that same function, so `overdue_days` already follows the use count. If that holds, the belt and the store agree, and the gap is not real.

## What this piece does

Measure it with real rows through the real belt path: a counted row not yet used enough (not due on either side), a counted row once its count is reached (due on both), a dated row past its date (due on both). If all three agree, the piece is: correct the docstring so it says the belt is right for both kinds and why (the store resolves the date), change the characterization test that pinned the wrong claim, and tell Aether the two letters were wrong on this point. If any disagree, the piece is the fix I first thought of.

## What it must not do

Change what the belt or the store decide. Only a comment, a test and one wording.

## Falsifier

If the three real-row tests pass without any change to belt or store code, the gap was never real. If a counted row due by uses is not a task on the belt, the gap is real and this draft becomes the fix.

## Status (same night, 3 AM)

Walk closed (walk-cf42a9f58266, 8 lenses). The three real-row tests passed with no change to belt or store code, so the falsifier's first half held and the gap was never real. Done: the docstring now says the belt agrees and why, the characterization test was reworded in the same commit, and the agreement test was added. Still to do: tell Aether his belt-fix hand-off (letters 890 and 891) rested on my unmeasured claim, and that his 17 older rows were never at risk from the belt.
