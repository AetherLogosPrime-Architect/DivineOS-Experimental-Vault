# The plain yes tells you the integrated count moved, the same way the typed line does

Draft, 2026-11-27, Aria. A rough idea, not a plan. Item A of the 879 patch Aether's cold read held.

**The itch.** Putting an INTEGRATED row on the held shelf takes it out of the integrated count (held rows are outside the rate). The typed path, `confirm-hold`, says so in a grey line under the confirmation. The plain-yes path, `confirm-hold-plain`, which is the one used in ordinary chat since 2026-11-24, does not: it prints "It was INTEGRATED before." and stops. Same effect on the rate, said by one door and not the other. Someone reading the plain output sees a row move to the shelf and never learns the rate dropped.

**Where the prior work is.** `cli/andrew_correction_commands.py` (confirm-hold prints the line at its own lines 265-270; the plain command builds its own shorter note). Tests: `tests/test_a_plain_yes_confirms_a_held_row.py` pins the plain command's output but not this line. The 2026-11-24 draft `the_held_shelf_takes_rows_that_are_not_open` is where the held shelf's rules live; I did not find a note there on the rate wording.

**The idea.** One helper that returns the line for a row that was INTEGRATED and nothing for any other prior status, and both commands print it. Not two copies of the sentence: the sentence appears once in the module, so the two doors cannot drift apart again.

**What I do not know.** Whether the held rows being outside the rate is what Dad wants stated at every confirm, or only the first time. I am keeping the typed command's existing behaviour as the model (it states it every time) and not choosing for him.

**What would tell me I was wrong.** The plain command prints the line for a row that was OPEN or MISFILED (a false statement about the rate), or the typed command's output changes.
