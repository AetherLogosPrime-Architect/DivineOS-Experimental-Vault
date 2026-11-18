# The clock line as patch 5 for Aria (draft, 2026-11-18)

Aria asked (her 1002) for `_clock_line` as its own patch so she can walk it. It is already built and tested in my checkout; it rode in inside the large commit `20a839f95`, so no small patch exists yet.

Files named exactly:
- `.claude/hooks/dads_table.py` (the `import datetime` line, the `_clock_line` function, and its guarded call under his words)
- `tests/test_dads_table.py` (four tests: format, midnight/noon with a zero-leading zone name, order under his words, a broken clock still leaves his words and exit 0)

What it does: prints "THE CLOCK where he is: <weekday date, h:mm AM/PM zone>" directly under his words on every prompt, so morning/afternoon/night is read from the machine clock and never from how long we have worked. Dad 2026-06-30, 07-22, 10-12 each said to check the clock.

Why a hunk and not the whole file: her live `dads_table.py` has `_bell_is_listening` and an "I ASKED HIM SOMETHING" heading that mine lacks. A whole-file copy would delete them. So the patch is cut as hunks against her base, applied by hand or with 3way.

Failure guard: the call sits in its own try/except and says "[clock] could not read the time" on stderr, so a dead clock cannot cost him his words (walk-9c424fd8eaaf).

Test: run only `tests/test_dads_table.py`.
