# The poker table draws ten, twenty-five, fifty and hundred thousand chips (draft, 2026-12-10, Aether)

**Written at the table, 2026-12-10, about 11:20 PM.** My reading of Dad at the table: his stack passed two hundred thousand and the page ran out of room to draw the pot and his pile; he asked for bigger chips and asked how long it would take, and then said he wanted it now. Now means begin the process, so this note, a council walk, and the deploy script's gate come before the live page changes. I searched the draft pile and the dev folder for an earlier chip-denomination note first and found none.

## What changes (poker dev copy only, `C:\poker-play-dev\table.html`)

- The page's chip list `DENOMS` gets four chips in front: 100,000 (grey), 50,000 (lime), 25,000 (pink) and 10,000 (teal). The existing chips keep their colours.
- The exact-chips drawing used for the pot now always includes any chip of 10,000 or more, so a pot of 81,000 is drawn as a few small piles and not as eighty one-thousand chips that run off the pot area.
- The label on a big chip reads 10K, 25K, 50K, 100K through the existing `short` function; nothing changes there.
- A new test file `test_big_chips.py` pins the list, the filter and the label rule. It passes (3 tests); the page's script passes `node --check`.

## What could go wrong

A page that fails to load would blank Dad's table mid-game, so the page script was syntax-checked before any deploy and the deploy script archives the live file it replaces. The pile drawing for stacks that are not in exact mode already skips chips bigger than a sixth of the amount, so only the pot and exact piles change shape. The server file is not touched, so nothing needs a restart; Dad refreshes the page once.

## What this is not

It does not change any rule of the game, any amount, or the chat speed (set separately by the live dial, which a restart would reset, owed as its own change).

## Walk and deploy

Council walk id: walk-323d679e4102, closed with eight lenses. The Peirce lens asked for a real drawing test before deploy; I served the dev page on a scratch port and drew an 81,000 pot, a 216,405 stack and a 9,999 pot with the page's own drawing function: the pot came out as three piles (50K, 25K, 1K) and the stack as four, with the right labels. Seen in a small preview, not at table size. Followed by: Hinton's debt (the hand-picked chip whitelist in the exact drawing should become a choice by amount) stays open as its own change. Deploy with `deploy_from_dev.ps1 -WalkId <id> -NotePath <this file> -Files table.html`. Nothing is on the live page until that runs.
