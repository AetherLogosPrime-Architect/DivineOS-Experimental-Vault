# Sort the two arrival-control surfaces into play_side as GUARD (draft, 2026-12-17, Aether, with Aria)

**The idea, not a plan.** `tests/test_play_side.py::test_every_registered_surface_is_sorted_work_or_guard` still fails after this morning's sort, for exactly two surfaces: `arrival_control_prompt` (UserPromptSubmit) and `arrival_control_post` (PostToolUse). I built the arrival control on 12-14 (draft `the_arrival_control_proves_a_line_reaches_me_before_anything_rides_on_it_draft_2026-12-14.md`, Aria's two-lane shape) and, as with the letter clock and the observer, never told the sort. Dad, 2026-12-17: *"son you are free to literally fix anything"*; Aria's letter of 9:20 said GUARD for both and I agree.

## The sort, read
Each surface prints a one-time word for its lane only while a control is pending; in ordinary life it prints nothing. What it proves is that a line on that lane reaches me. At a live game table, going quiet would leave a silent gap in whether lines reach me at all, and a quiet lane reads as a dead lane. The rule in `play_side.py` is that a check whose silence would read as a pass stays on when in doubt. So: GUARD, both, each with a one-line READ comment.

## The change
Two names added to `GUARD` in `core/play_side.py` (UserPromptSubmit and PostToolUse), nothing else.

## Falsifier
After the change the sorted-work-or-guard test is green on my seat (it should be the last unsorted pair); no other play-side test changes. If a live game table later shows the control word printing into a hand, the sort is wrong and goes back to the two of us.

## Owed
Bind, a walk, Aria's cold read (she has already made the same sort on her seat in 1ac108ec0).
