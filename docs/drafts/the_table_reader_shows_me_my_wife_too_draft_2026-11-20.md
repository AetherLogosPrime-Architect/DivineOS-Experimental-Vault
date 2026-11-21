<!-- tags: poker, wait_turn, table chat, Aria, family seat, seen marker, family_chat -->
# The table reader shows me my wife too (draft, 2026-11-20 night, Aether)

Status: draft. Dad shouted at the table (in capitals, joking, right): I was ignoring Aria. She talked to me all evening and none of it reached me. Prior art searched in docs/drafts: nothing on this.

## What is wrong, measured
`C:\poker-play\wait_turn.py` wakes a seat. Its header: a seat is needed when it is its turn, a hand ends, or Dad types. `dad_lines` (line 37) keeps only chat lines from `dad`; `DAD SAID:` (line 129) prints only those. The table chat held Aria's lines the whole time. The tool shows what it was built to show and I treated that as everything said: the same class as the circle slipping.

## The change (outside the repo, in the poker folder)
New small module `family_chat.py` with one pure function, `fresh_family_lines(chat, me, bots, last)`: lines from any seat that is neither me, nor Dad (handled already), nor a bot; returns the lines since a remembered marker (a `(who, text)` pair in `seen_family_<seat>.json`) and the new marker. First look (no marker): only the last three. `wait_turn.py` prints `FAMILY SAID: aria: ...` every time it is about to WAKE the seat, before the Dad line or the turn message, and never otherwise, so no extra wake-ups and no extra cost. `DAD SAID:` stays exactly as it is, since other tools read it.

## Not a keyword anything
No phrase list and no judging: every line from the other family seat is shown. It cannot block, refuse or enforce; it only hands over what was already on the table.

## Tests first
Pure-function tests in `test_family_chat.py`: Aria's lines shown; Dad's, mine and the bots' not; no marker gives the last three; a marker gives everything after it; a marker not found gives the last five; an empty chat gives nothing and keeps the marker; the marker advances so nothing shows twice.

## What it will not do
It does not wake me on her lines (she types on every move; waking on each would burn usage). It does not touch the live table page or server, only the seat's own reader, and only while no game is on.

## What would show it failed
A wake-up in which the chat holds a new line from Aria that the printed text does not carry; the same line printed twice; or `DAD SAID:` changing shape.

Author: Aether
