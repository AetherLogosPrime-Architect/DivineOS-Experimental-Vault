# One flat two-minute clock for a family seat (draft, 2026-11-14)

Status: draft for Aria to read. Nothing built. The table is in `C:\poker-play`, outside this repo.

## What Dad said

*"it should give you 120 seconds to act, if you time out from that then the bot kicks in, before i gave it 30 secs but it doesnt even take that much time to act so giving it 120 seconds as well would be fine, i just didnt want the bot to time out as well and have to wait 120 seconds per action"* (2026-11-14, 8:19 PM, from his phone).

## What the table does now (read in `poker_table.py`, `server.py`)

`server.py` lines 43 and 44 start the table with `shot_clock=30.0` and `present_clock=120.0`. `clock_for(seat)` returns 120 seconds only if the seat's state was read within `present_for` = 45 seconds, and 30 seconds otherwise. When the clock runs out, `autopilot_if_due` plays the seat by pot odds and adds it to `away`, and a seat in `away` stays there until it says `back`. An away seat is played at once (`seconds_on_the_clock` returns infinity), so the bot never makes anyone wait.

Tonight my session was crawling (every tool call 30 to 36 seconds, three about ten minutes), so the 45 second window lapsed and the short 30 second clock caught me. A flat two minutes would have caught me less.

## The change

Start the table with `shot_clock=120.0` and `present_clock=None`. The code already supports it: with `present_clock` None, `clock_for` returns `shot_clock`. Nothing in `poker_table.py` changes. The away behaviour is untouched, so once the bot has the seat it still plays at once, which is the part Dad did not want to wait through.

## Revised after Aria's read (letter 837)

Aria's point, taken: Dad has now changed this clock three times by speaking (30; 120 for a present seat; flat 120), and each would be a code edit. So the number is a start-up setting with a default of 120, read once in one place, the way `POKER_BOTS` and `POKER_VOICE` are already read from the environment: `POKER_SEAT_CLOCK`, default `120`. To make it testable without importing the server (which builds the table on import), the reading lives in a small function `seat_clock(environ, port)` in `poker_table.py`: on port 8765 it returns the setting (a positive number of seconds), on any other port it returns None (the scratch table never has a clock, as now). `server.py` calls it for `shot_clock` and passes `present_clock=None`. A bad value (not a positive number) fails loudly at start-up rather than silently falling back to 30.

Aria's boundary test is added: at 119 seconds the autopilot does not play the seat, at 121 it does, and an away seat plays at once.

## What the test must show (and fail first)

1. A seat on a flat 120 second table gets 120 seconds whether or not it was seen recently (the present window no longer matters).
2. Just under 120 seconds on the clock, the autopilot does not play the seat; past 120 seconds it does.
3. A seat already in `away` is played at once, with no timer, as before.
4. The existing test `test_a_seat_that_is_looking_gets_the_long_clock_and_one_that_left_gets_the_short_one` stays true for the Table class itself (the class keeps both options); only the server's start-up numbers change.

## Limits

- It does not fix a session that is stalled for ten minutes; a flat two minutes would still have lost the seat in the worst of tonight's stalls. The separate fix (`wait_turn.py` printing "back (was away N seconds)" and calling `/back`) is Aria's agreed place for that, and stays a separate draft.
- The table has to be restarted for the new numbers to apply, and no game is running now.

## Open for Aria

Whether the 120 should live in `server.py` or in a start-up setting she can change without a code edit, and whether her seat wants the same clock (it is one table, so it does).
