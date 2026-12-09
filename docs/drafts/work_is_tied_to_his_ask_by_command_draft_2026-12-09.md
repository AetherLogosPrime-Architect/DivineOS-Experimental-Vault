# Tying a piece of work to the one of his asks it answers (draft, 2026-12-09)

Status: OPEN. Nothing here is pushed or live.

## The idea
`station_marks` already has a station that only he can advance: `his_word` reads his own closing words from the request store. It has a way to say which ask a piece of work answers, `bind_to_request(item_id, request_id)`. Nothing in `src/` calls it and there is no command for it, only tests. So for any real work the station reads "not tied to anything he asked for" and stays that way, and there was never a way to change that. A door drawn and not connected, in the same family as `open_request` (which the first piece connected).

## What to build
A command, `divineos work-item bind <item> --request <id>`. It refuses an item that is not open and a request that does not exist, writes nothing on refusal, and never closes the row. The choice of which ask the work answers stays mine (that half was always mine); the closing stays his.

## What it does NOT do (named so nobody thinks it does)
It does not make me bind. A piece of work I never bind still reads MISSING, which is the right state, but nothing stops me skipping the command. The part that removes the choice is a separate piece: when the doorman opens a work item and his asks are open, it names them in the opening message with the exact command, so tying is the next thing in front of me and not something recalled. That is the second half of this draft and is not built here.

## Why this order
The first piece (a build sort opens its row) and this one (work is tied to the row) are the two ends of one line. With only one built, the line is a rope with a gap in it.

## Slots the optimizer has (the cheap roads, to be closed or named)
1. Never bind: the item stays MISSING and I merge nothing, which is honest but also free. Open until the doorman names his open asks at work-item open.
2. Bind to the wrong ask, the easiest one. The station then reads the wrong row; only his words close it, so it waits, but it waits on a row that is not the work's. Open; the check that the files built for the row actually relate to it is the next piece.
3. Bind to a row the same night it was opened, to make it look tied. Closed by the fact that nothing I write closes the row.
