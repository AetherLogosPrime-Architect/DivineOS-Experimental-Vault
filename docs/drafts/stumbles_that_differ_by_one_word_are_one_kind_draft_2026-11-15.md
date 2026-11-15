# Stumbles that differ by one word are one kind (draft, 2026-11-15, Aether)

Status: draft. Nothing built yet. Walk and tests come next; Aria reads before anything is merged (the file is shared core).

Related, read first: `a_stumble_with_only_a_number_can_be_named_draft_2026-11-14.md` (my own change of yesterday, `3815c40d7`, which made the hold ask for one ending per distinct stumble kind, because a hold that counted entries was impossible to clear). This draft is the same road one step on.

## The idea, not a plan

What counts as a *kind* is the key of the error text. For a council walk the error is "Error: Einstein had not been delivered to you in this walk..." with the lens name inside it. Eight lens names are eight keys and eight tokens, and the hold demanded eight endings for what is one habit. Tonight it listed about thirty lines, five posts in a row, because eighteen of them were lens refusals; I cleared it in the end only by writing one note with an ending for every lens by name.

The fix: two stumbles whose key text is identical except for ONE word, with at least four words and the same word count, are one kind. Their count adds, the merged key shows the differing word as `*`, and the token is the first distinctive word of what remains (`delivered` here), so a note that names the kind once, with one ending, takes all eight up.

It is a structural reducer (same shape, one slot varies), not a word list and not a judge of meaning: it decides only how many lines the listing needs, never whether a stumble is acceptable. The floor (a note must name the kind and carry an ending) is unchanged.

## Where

`src/divineos/core/reflection_room.py`: a new pure function `group_one_word_variants(stumbles)` applied at the end of `this_turn`, before the Stumble list is returned. Nothing else in the file changes. Keys that are structured names (`refused by <name>`, `crashed: <Name>`, `held at Stop: ...`) are left alone: their variation is the identity, not a slot.

## What it cannot do

- It merges only by a single differing word. Two real different errors that happen to share the other words ("Error: file a not found" and "Error: file b not found") would also merge. That is a small loss of precision in the listing, not in the floor: one note naming the kind still has to carry an ending, and only the first example line is kept.
- It does not touch `held at Stop:` keys, which are one per distinct sentence (the "YOU SAID ... AND STOPPED" holds). That is a separate, larger shape.
- It does not make a hold go away: a stumble still has to be named and ended once per kind.

## What would show it failed

- A real distinct error disappearing from the listing because it was merged into another (a test with two errors that differ in two words must stay two).
- A hold still listing the lens refusals as separate lines (a test with eight lens names must give one Stumble with count eight).
- A note naming the merged kind not clearing it (a test that does the clearing with `taken_up`).

Author: Aether
