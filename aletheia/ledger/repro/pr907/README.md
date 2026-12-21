# #907 (Aria's, head 4a4b58594): his asks stay open until live

Read 2026-12-21 by Aletheia. Merges CLEAN onto main ec6bc689e (tree c5490ecfe6). Full suite (receipt PR-907-4a4b58594.md): 3 failed of ~18,500: the 2 pre-existing test_video_tool_frame_times, 1 timing test that passes alone; the PR's own tests FAIL on an assertion with main's code put back (a real negative control); 22 files, all 6 pieces.

## What held (13 of 14 planted faults caught by its own tests; mutate.py + ledger/proof/my_tools/spec_pr907.json)
Binding: a second bind cannot quietly replace the first; an unreadable tie file is not read as "tied to nothing"; binding to an ask that does not exist is refused; item names with slashes or `..` are refused and a bind needs an OPEN item (checked in station_marks, already on main). Standing sort: needs a place, the place must be a file that exists, another kind cannot carry a place, and a place deleted after the sort reads "MISSING now". A build sort opens his row in his words, and a re-sort does not open a second. The doorman shows at most three asks, shortens a long one, and a broken store cannot take the refusal text down.

## What I found (HOLD, narrow)
`real_notices.py <src>`: the REAL goal-filing function (`derive_and_set_goal_from_prompt`) fed the real notice shapes this harness sends (copied from this session), Dad's real messages of today, and mixes, on main and on the merged tree.
- **The headline works.** On main, two real machine notices were FILED AS HIS GOALS (a task notification with a long summary, and a system-reminder block); on the merged tree all 7 notice shapes file nothing.
- **But three mixed shapes are worse than main**, and the PR's own tests mask it (`test_a_real_ask_that_mentions_a_tag_in_a_sentence_is_still_his` asserts only that SOMETHING was filed, never WHAT; the one planted fault that survived, A13 `prompt = strip_envelopes(prompt)`, is that line):
  1. his sentence `Fix the way a <system-reminder> tag is shown to me` is filed as **'Fix the way a'** (main: the whole sentence);
  2. a closed mention `Fix how <system-reminder>x</system-reminder> looks to me` becomes **'Fix how looks to me'**;
  3. his words followed by the bracketed banner are filed WITH the banner inside the goal: `Please fix the letter monitor tonight [SYSTEM NOTIFICATION - NOT USER INPUT] This is an automated background-task...` (main: clean).
  4. (named by the PR, and a regression from main) a notice cut off, then his real words: nothing filed; main filed his words.
- Cause (`goal_text.py`, `harness_envelopes.strip_envelopes`, an existing shared function the PR newly routes filing through): it deletes any literal envelope tag, whether the tag is a wrapper or a MENTION in his sentence, to the end if it never closes; it does not know the bracketed banner.
- Not run: his-voice and the night notes' schedule (the PR says the night half is built against a rewrite not on main).
