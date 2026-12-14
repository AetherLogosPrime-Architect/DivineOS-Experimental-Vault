# Two messages with the same words are two turns (draft, not built)

2026-12-14. Reach `reach-375cf44e5ea0` (one hit, the compass `reflect` command, not relevant, disposed). Walk `walk-d94f2ea28f65`, eight lenses. Searched first: `the_reflection_room_reaches_main_draft_2026-11-04.md` and `tests/test_reflection_room.py`; neither says anything about identical texts.

## What went wrong, in one picture

A clerk is told to hand me only the complaints filed since the customer last spoke. The customer says the same word, "proceed", forty-two times in a row, each a separate visit. The clerk decides they are one long visit with the same sentence written out again and again, so he hands me the complaints from the whole run every time, and I file the same causes four turns running.

## What I found, read from the code and from my real log

`_turn_start` in `core/reflection_room.py` (lines 141-162) finds his latest message, then walks backward while earlier messages carry the same words and moves the start to the earliest one. It was written for a real case: the harness re-writes one queued message as a bookmark copy again and again through a turn, and taking the last copy moved the start forward (replay 2026-09-26). But the reader of his words says the opposite in its own docstring (`his_message.py`, lines 333-335): never merge by text, he repeats himself on purpose, a repeat is signal.

Measured on my real transcript, not assumed: the current start lands at index 2, the very edge of the log; 103 heard records of the one word are merged into one turn; 12 stumbles are listed.

**My first design was wrong, and the same measurement showed it.** I planned to walk back only across bookmark copies and stop at the first dated copy. In the same log, only 8 of 102 heard records are dated copies and 94 are re-written bookmarks, and bookmark copies appear right after my replies too (the pattern reads `DbbEbEbDbb`, a dated message, bookmarks, replies), so neither "dated" nor "after a reply of mine" marks a new message reliably.

## The change

The log already has the instrument: the harness stamps every arrival in his seat with its own id, a time and an origin (`arrival()` in `his_message.py`, lines 392-410; kind `human` for his, `task-notification` for notices). On my real log: 112 arrivals are stamped human, 42 of them start with "proceed", and the 42 have 42 distinct ids. So `_turn_start` becomes: the latest record whose arrival is stamped `human` is the start. If the log carries no such stamp at all (older logs, the 2026-09-26 replay shape), it falls back to today's behaviour unchanged, the same way `opener_kind` keeps UNKNOWN. A notice never starts a turn; a message he typed while I worked (a queued attachment stamped human) does.

## How it can fail

A log with no stamp falls back to the merge by words, so the defect survives wherever the stamp is missing (stated, and pinned by the existing bookmark test as the control). A stamp the harness changes in a future version would send every turn to the fallback and say nothing; I name that here and do not guard it, because a loud guard would be a new gate on a path that has to fail soft. A resumed session copies records into a new file (the reader says 1,902 uuids appear twice in 400 transcripts); a duplicated stamped record has the same uuid, and the latest copy is still the start of the same message, so the stumbles between are unchanged.

## Tests (red first, real shapes)

Beside the existing bookmark test: two stamped human messages with identical words and a refusal between them are two turns (the first one's stumble does not reach the second); the second of two identical stamped messages owns its own stumble; a notice stamped task-notification does not start a turn; a queued attachment stamped human does; a bookmark copy after a stamped message keeps the stamped message as the start; a log with no stamp keeps the old merge (the 2026-09-26 case). And a check on the real log, read-only: the new start for my transcript is the 42nd proceed, not index 2.

## Status

Reach disposed, this draft, walk walk-d94f2ea28f65 (eight lenses, closed after the findings). Tests next, then the change in a clean copy cut from main, then it runs on my next reply after a run of identical messages.
