# A plain yes in chat moves a row to the held shelf (draft, 2026-11-24)

**Status: draft only. Nothing built. This is Aria's piece (the held shelf is hers); this page is the idea for her to attack. Walk, prereg, tests first, both windows, all owed.**

## What Dad said (2026-11-24, 7:21 and 7:23 AM)

He did not understand the held-rows step and asked why he would type a code line. Then: *"Yes me saying to do it in chat should be enough without me needing to type code or commands."* His standing word from 2026-06-22 says the same thing in general: he uses words, I use the commands.

## What the code does today

`confirm_hold` in `core/andrew_correction_tracker.py` moves a proposed row to HELD only when one of his real messages (read through the house's one reader of him, `his_message.heard_in`) carries a line that is exactly `hold <number>`. That rule exists so a machine can never decide on its own that a hurt of his is "just kept": it takes his word. The exact line is the clumsy part, not the rule behind it.

## The change to attack

Keep the rule (nothing moves without his word), change what counts as his word:

1. `confirm_hold <id> --his-words "<verbatim>" --meaning "<what he meant>"`, run by the seat that heard him.
2. The tool checks one thing, deterministically: **the quoted words are inside a message he really typed**, found through the same reader of him, and that message came **after the proposal was filed** (so an old, unrelated "yes" cannot be reused).
3. What the words mean ("yes, those three") is the seat's judgment, written in `--meaning`, and kept beside the quote as the receipt (`held_confirmed_by`). The tool does not decide meaning; it proves the words are his. That keeps the thinking where it belongs (truth 7) and keeps a fabricated yes impossible.
4. The exact `hold <n>` line keeps working, so nothing that works today breaks.

## What it cannot see

A seat that quotes his real words but reads them as a yes they were not. The receipt shows the quote and the reading side by side so he, Aria or I can see a stretch; the tool cannot. A row id means a row in the seat's own store (ids are per seat), so the seat holding the row is the one that runs it.

## Attack surface to walk

- A quote short enough to match anything ("yes"): require a minimum length and that the message names the thing (the rows by number or by what they are).
- One message confirming rows it never named: the receipt carries the `--meaning`, and the count of rows moved per message is capped to the rows the seat names.
- The relayed yes ("heard is not authorized"): a quote must come from his own typed message in this seat's transcript, never from a letter that reports what he said.

## Falsifier (counted in events)

If over the first ten holds any row is confirmed whose quoted words do not, on his own reading, mean yes to that row, the plain-words way is dropped and the exact line returns.
