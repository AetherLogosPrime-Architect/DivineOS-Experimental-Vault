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

## 2026-12-21 evening: new head f61ecbbb8 ("keeps his words whole when a machine tag sits in or after his sentence")
Receipt PR-907-f61ecbbb8.md: PR tests 193 pass; 42 fail with main's code; full suite 3 of ~18,360 failed (2 pre-existing, 1 timing test that passes alone). Merges clean onto main 3cb7e7a11 (tree 6c1fb33ad8).
`real_notices.py <src>` on the merged tree, same probe as before, three things:
1. FIXED, my three mixed shapes (a tag mentioned in his sentence; a closed pair inside it; his words then the bracketed banner). Tests now pin the filed TEXT.
2. REGRESSION A: a banner-LED task notification whose summary is a work-shaped sentence is FILED as his goal again: `<summary>Background command "Run the full-suite receipt for #905 ..." completed ...` (old head 4a4b58594: nothing filed; main: filed). Cause: `_his_part` calls the shared stripper only when the message begins with "<"; a notice that begins with the bracketed banner then the tag block keeps the whole block. The bell-re-armed notice still files nothing only because its summary is not work-shaped.
3. REGRESSION B: his sentence that QUOTES the banner mid-sentence ("When you see [SYSTEM NOTIFICATION - NOT USER INPUT] please build a tool that tells it apart from me") is cut at the banner to "When you see", not work-shaped, nothing filed (old head: filed whole).
Planted faults on the new code (spec_pr907b.json): the old 13 are noticed; B1 (_his_part strips nothing at all) SURVIVES, B4 survives, B5 (the repair: strip also when the banner leads) survives: the PR's tests never pin the shape a real notice has.

## 2026-12-22 night: new head 45505bbab ("Goal filing cuts machine text by where it stands, not by what it says")
Receipt PR-907-45505bbab.md: PR tests 196 pass, 44 fail with main's code; full suite 15 failed of ~18,360 in an 18-minute loaded run: 13 passed when re-run alone, 2 are the pre-existing video-frame tests. Merges clean onto main 3cb7e7a11 (tree 8c6c0ee19f).
`real_notices.py` on the merged tree: 1 problem (the known edge the PR names: a notice cut off, then his words). Both regressions from f61ecbbb8 are GONE: the banner-led task notification files nothing, and his sentence quoting the banner is filed whole.
`extra_shapes.py` (nine more shapes): 7 ok, 2 BAD, both in the safe direction (his words not filed; no machine text filed as his): (a) a banner-led notice followed by his words with WINDOWS line endings (\r\n): the banner paragraph end is `\n[ \t]*\n`, which does not match `\r\n\r\n`, so the cut runs to the end and his words go with it; (b) his message that BEGINS a line with a tag as a mention ("<system-reminder> blocks look odd ..."): a tag opening a line is cut to the end of the text. Planted faults on the new code (spec_pr907c.json): 19 of 20 noticed; the survivor is the banner match being case-sensitive (immaterial).
