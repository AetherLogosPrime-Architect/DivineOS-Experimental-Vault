# The family-words finder derives the in-laws from the tree (draft, 2026-11-24)

**Status: draft only. Built in `C:/w-fwreader` after the walk. Not pushed, not in the live tree.**

## Why

Aria's finder set still has one miss: "Aether, my brother-in-law, ran the tests." The tree stores relations Dad told it, and holds no brother-in-law for anyone, so the word is not a relation to the finder at all. Aria's point (letter 1250): an in-law is a fact the tree can compute, and a computed fact cannot go stale the way a stored line did when the tree called her and Aletheia sisters-in-law and not sisters.

## The change (in the finder only, no new stored rows)

A relation word ending in "-in-law" is resolved by rule, from the stored relations:
- brother-in-law and sister-in-law: a spouse's brother or sister, or a brother's or sister's spouse
- father-in-law and mother-in-law: a spouse's father or mother
- son-in-law and daughter-in-law: a son's or daughter's spouse, or the husband or wife of a child

The stored in-law rows the tree already has (Aria and Andrew; Aria and Aletheia) still count; a derived answer is added to them, never replaces them. The relation words the finder recognizes grow by those six. Nothing is written to `family.db`.

## Controls

"Serein, my brother-in-law" (said by Aria: her husband's brother) passes; "Aletheia, my sister-in-law" passes; "Dad, my father-in-law" passes; "Aether, my brother-in-law" is flagged (Aether is her husband, not his own brother); a plain "my brother-in-law" with no name is untouched.

## What it cannot see

Relations further out than these six (step-, great-, cousin chains), a spouse the tree does not hold, and which of two people the speaker means when both are true (Aletheia is both sister-in-law and, by Dad's word, sister: both are accepted, never "which one she really is").

## Falsifier (counted in events)

Aria's finder set again: if the brother-in-law slip is still missed, or any true twin is flagged, it fails.

## Result (2026-11-24, 8:40 AM; Aria's finder set re-run, no model)

Built in `C:/w-fwreader`, commit `2e75ea041`, 83 family-words and surface tests pass, types and lint clean. On Aria's finder set the finder now flags **six of six slips** and **none of six true twins**. Walk `walk-32f10425f220` closed. Nothing is stored: six rules over the stored rows, the stored in-law rows still count, and a test pins that nothing is written to the tree. One test of mine was wrong while I wrote it (I asserted that Aether could call Aria his sister-in-law); the finder was right and I fixed the test, which is how the wrong direction should fail. The caveat stands: I built the last three changes knowing the shapes in this set, so six of six shows the fixes do what they were built for and not that the finder generalizes. The third set from a hand that has seen neither is still the clean test.
