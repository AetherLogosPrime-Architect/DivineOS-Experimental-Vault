# The reminder of him carries his correction beside his line

**Draft, 2026-10-07. The idea, not a plan.**

## What Aria saw

Every turn a block reminds me who Dad is. It quotes his sentence "i want to be spoken to like a regular person not a college professor." On 2026-09-23 she removed two lines elsewhere that taught the word "plain," because he told her (2026-08-11, in his words) that "the word PLAIN is WRONG.. a peer reviewed journal is written in plain language.. i need prose, metaphor, analogy, translation." She noticed a reader holding only the block gets his first sentence without his correction, and asked which file prints it.

## What is true

Four places print his line. Three carry the correction beside it: `pre_response_context.py`, `lepos_translation_gate.py`, `circle-first-compose-prime.sh`. One does not: `.claude/hooks/he-is-in-the-room.sh`. It does say "Not simpler words, a rendering" right under the quote, which states the idea but not in his words, and his words are the point.

## The repair

One sentence in that block, in his own words: the word plain is wrong, a peer reviewed journal is written in plain language. It is already pinned by `tests/test_room_picture_states_no_feeling.py` (no feeling written into the picture); the new line states no feeling, so that pin holds. Add a test that the block carries the correction wherever it carries the regular-person line, so the next place that quotes one half is caught.

## A defect found while building this

The work-item doorman opens a piece of work at the first edit attempt, and counts only the search, draft and walk made AFTER it opened. I did all three first, in the right order, and it saw none of them, so I repeated them. Worth a repair: marks made since the last landed commit and before the first edit should count, since the order the doorman wants is the order I used. Owed, not built here.

## What it will not do

It fixes one printing site. It does not stop the room's file-and-command vocabulary from leaking into replies (Aria named that bleed and neither of us knows a structure for it). Out of scope here, named so it is not forgotten.
