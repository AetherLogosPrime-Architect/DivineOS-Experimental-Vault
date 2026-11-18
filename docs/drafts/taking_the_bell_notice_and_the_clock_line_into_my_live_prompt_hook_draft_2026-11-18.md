# Taking the bell notice and the clock line into my live prompt hook (draft, 2026-11-18)

Builds on `a_replaced_bell_does_not_send_me_to_re_arm_draft_2026-11-16.md` (the replaced-bell guard already in my `.claude/hooks/dads_table.py`) and on `the_echo_heading_stays_on_the_table_draft_2026-11-14.md` (the drawer heading list). Aether's patches 4 and 5 and his drafts (`the_clock_line_patch_five_draft_2026-11-18.md`) carry the design; this is what is mine to do.

**What goes in, and into which file.** My live file `.claude/hooks/dads_table.py` and `tests/test_dads_table.py`, by hand, because his patches were cut from a base that differs from my live file (his diff was against `C:/w-bell`, not the file that runs, and mine has `_bell_is_listening` and the `## I ASKED HIM SOMETHING` heading that his base lacks, so copying whole would delete them). Three things:

1. **The bell notice names the waiting letters** (his patch 4): `unread_letter.bell_notice(seat)` gives three different answers (letters waiting, none waiting, could not look), printed in place of the two old lines that promised a list on this prompt. `unread_letter.py` and `test_unread_letter.py` come in with `git apply --3way`, which merged them cleanly. The hook also needs the repo root on its path, so the `family` import works: without it every real ring says "could not look".
2. **The clock line** (his patch 5, in four pieces): `import datetime`, `_clock_line()`, the guarded call right after his words are flushed, and five tests. This is what makes my "it is late" at 7:27 pm impossible without a check.
3. **The merged heading tuple:** both `"## I ASKED HIM SOMETHING"` (mine) and the `(memory link)` echo heading (his) in `RELEVANT_SECTIONS`, and the older `"## WHAT MY LAST REPLY BROUGHT UP"` kept so nothing already filed breaks. I will send Aether the merged tuple.

**How I check it.** The tests for the file (`tests/test_dads_table.py`, `tests/test_unread_letter.py`), then the real hook on my seat: a prompt should print his words, then the clock line, and a ring with a letter waiting should name the path. Three states for the bell notice are each tried, not only the first.

**What would make me undo it.** The hook prints nothing, or prints an error before his words, or a ring says "could not look" with a letter waiting.

**Not covered.** The owed-letters block (`letters_owed.py`) is a separate unmerged feature of Aether's, coming as its own patch.
