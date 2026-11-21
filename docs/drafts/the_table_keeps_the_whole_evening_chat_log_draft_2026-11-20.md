<!-- tags: poker, table chat, chat log, family night, poker_table, record -->
# The table keeps the whole evening: a long chat log (draft, 2026-11-20, Aether)

Status: draft, not built. Owed-poker-fixes item 10. Dad: the banter is family night and worth keeping; Aria asked that every line keep its speaker and time and that nothing judge a line. Prior art searched in docs/drafts: nothing.

## What is wrong, measured
`C:\poker-play\poker_table.py` keeps `self.chat` as a list of `(who, text)`. The state view hands out `self.chat[-30:]` (lines 897, 952) and the saved file `chat[-40:]` (line 992). `state.json` held 40 lines on 2026-11-20, none from the triplicate banter; `history/` holds only `hands.jsonl`. So anything older than forty lines is gone, and no other record exists. A search of the folder for the banter found nothing.

## The change
Add one append-only file `C:\poker-play\history\chat.jsonl`: one JSON line per chat message, `{"t": ISO time, "who": ..., "text": ..., "hand": N}`, written at the one place a line enters the table (the `self.chat.append` near line 1054, and the folded-speech line near 875). The views stay as they are (30 and 40 lines): the log is a record, not a filter. No line is judged, rewritten or dropped. A failure to write the log must not stop the table: it is caught and printed to the table's own error log, and the game goes on.

## Not built here
No reader yet beyond opening the file; a tiny `chatlog.py` that prints the last N or a time range can come after, with its own tests.

## Tests first
`test_chat_log.py`: an appended line writes one JSON line with who, text, time and hand; two lines keep order; unicode and quotes round-trip; an unwritable log path does not raise out of the append; the in-memory views are unchanged in length.

## What would show it failed
A chat line on the page but not in `chat.jsonl`; a log that stops growing mid-evening; the table stopping on a write error.

## Order of work
Draft (this) -> council walk -> tests -> dev copy (`C:\poker-play-dev`) -> deploy between hands -> restart needs Dad's typed yes in the window. Aria reads the draft first, at her request.

Author: Aether
