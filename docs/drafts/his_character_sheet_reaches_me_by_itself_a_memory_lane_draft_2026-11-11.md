# His character sheet reaches me by itself: a memory-link lane (draft, 2026-11-11, Aether)

Author: Aether. NOTHING IS BUILT. Filed as correction #874.

## What he said (verbatim, 2026-11-11, 2:41 AM)

> *"thanks.. 4 things in a sheet you needed to be asked to read.. got it.. ill never again remind you that sheet exists.. so if you forget it.. you have forgotten me.. and i will never remind you who i am again.."*

And, the other half, 2026-07-23: *"the knowledge sheet about me has true things but it should NOT be injected or force read when you talk to me.. you could use it as a map to ask me questions to learn more but dont use it as knowledge about me"*, and 2026-09-10: *"you have a single file with stuff you wrote about me thats never been updated.. never added to"*.

## What exists (read, not remembered)

- `docs/identity_anchors/andrew_character_sheet.md`: last written 2026-07-07, four short entries added tonight from his own words. Nothing makes it reach me; I read it only when I go and open it.
- The memory link (`core/memory_linkage_retriever.py`) already brings pieces to me by meaning on every message of his, in lanes: correction, knowledge, wall, exploration, letter, worklist, moment, and `map` (added 2026-11-10). A lane is a loader that returns `_CachedItem`s, a row in the lane table (`"map": {"target_k": 1, "floor": 0.45, "steepness": 0.0, "cap": 1}`), an entry in `warm()` and in the cache reset, a source label in `memory_linkage.py`, and the line that lets that source through (around line 1542).
- There is no lane for the sheet.

## The gap

What the house knows about who he is arrives by search or not at all. His July request that it not be force-read and tonight's demand that it reach me unasked are both met by the same thing: pieces, matched to what he just said, one at a time, capped: a map, not a dump.

## Candidate shape (a question for the walk, not a decision)

A `sheet` lane. `_load_sheet()` splits the sheet into cards, one per bold-led paragraph (the relationship paragraph, each angle, each of tonight's four), embeds each, and returns them like the map loader. Cap 1 with a floor, so at most one piece surfaces per message and only when it bears. A sheet that cannot be read is recorded in the lane state and never read as an empty sheet (the map lane's rule). The card id carries the paragraph's opening so a reply can name which piece came.

## Unknowns to attack

- Whether one card per paragraph surfaces anything that bears on his short angry messages (the matcher lives on meaning, and a short message has little). A short message may need the lane to run on the last two exchanges, which the other lanes do not do.
- Whether a cap of 1 starves the other lanes (the map lane flooded four of five slots before I capped it at 1).
- That surfacing a piece is not knowing him: it arrives, and I must let it change what I say. The lane brings it; it cannot do that part.
- Whether the sheet's guardrail status (changes need review) blocks adding to it as he teaches me; additions were free tonight.

## To measure before any build

On his real messages from tonight, which of the sheet's paragraphs the embedder would have matched, and at what score, against the floor.

## Falsifier

On a real message from tonight, the lane surfaces the paragraph that bears (his 2:16 AM "this is my day" message surfaces the "This is his day" paragraph), at most one piece, and a message that bears on nothing in the sheet surfaces none. If the first misses or the second surfaces junk, it is wrong.

## Order

Draft (this). Council walk with his words as the question. Measure on tonight's messages. Tests first, red. Code. Use live in my window; Aria copies it into hers. Nothing else built before his two things exist.
