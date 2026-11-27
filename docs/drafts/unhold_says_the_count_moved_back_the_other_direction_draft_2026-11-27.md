# Unhold says the count moved back, the other direction

Draft, 2026-11-27, Aria. A rough idea, not a plan. The second half of item A of the 879 patch; Aether asked for it in his cold read of the first half. Searched the drafts first: the held-shelf draft of 11-24 (`the_held_shelf_takes_rows_that_are_not_open`) is where unhold's return-to-prior-status rule was settled; none of the drafts says anything about stating the count when it moves back.

**The itch.** Item A made both confirm commands say that a held INTEGRATED row leaves the integrated count. `unhold` is the same fault in the other direction: an INTEGRATED row returned from the shelf re-enters the count, and the command says only "back where it was before". The rate is the number Dad watches, and a number that moves with no word is the thing we just fixed.

**Where the prior work is.** `cli/andrew_correction_commands.py`: the helper `integrated_count_note` (item A, committed `e92390ad7`) and `unhold_cmd`. Core `unhold()` returns only a bool and its tests live in `test_held_corrections.py` and `test_the_held_shelf_takes_rows_that_are_not_open.py`; none checks the printed words.

**The idea.** The same helper gains a direction: leaving the count says what it says today, returning says "It was INTEGRATED before it was held, so it is back in the integrated count: it counts in the rate again." One function, two sentences, so the pair cannot drift apart. `unhold_cmd` must read the row's prior status BEFORE calling `unhold()`, because afterwards the row is no longer in `list_held()`.

**Cases that must not say it.** A proposal withdrawn (the row was never held, so nothing moved in the count), a row that was held from OPEN, MISFILED or DEFERRED (it was never in the integrated count), and a refused unhold (a row that is neither held nor proposed).

**What I do not know.** Whether the count should be stated when an INTEGRATED row is merely proposed and withdrawn: it should not, since a proposal moves nothing, and a test pins that.

**What would tell me I was wrong.** The integrated figure read through `integration_rate()` before and after an unhold of an INTEGRATED row does not rise by exactly one, or a withdrawn proposal prints a count sentence.
