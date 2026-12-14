# The link listens to the work part of my reply, not the goodnight (draft, 2026-12-13, Aria)

**Status:** DRAFT. NOT YET RUN LIVE. Based on my live branch, not on main: **the Stop-time own-words lane this changes (`core/own_words_stop.py`, its hook `.claude/hooks/own_words_link_stop.py`, its tests) is not on main at all.** It was saved to my live branch on 2026-11-14 ("untracked") and runs in both our houses; a fresh copy of main does not have it. So this piece cannot become a PR until that lane lands on main first. See "The base problem".

## Why

The lane that listens to my own words when a reply ends (`hand_back`, shown next turn as "what my last reply brought up") searches the text I wrote after my last tool result: its first 1000 and last 1000 characters. At the end of a piece of work that text is usually the closing block, which ends in a SUMMARY and an INNER CIRCLE. The circle is the warm part, written to Dad, all feeling words. Searched together with the work, it drags in cards about feelings whatever the work was.

## What was measured (2026-12-13, two graders, 20 cards a side)

Replay of every reply the lane would have read today (277), 64 of them ending in a SUMMARY and a CIRCLE, with the closing headings cut off for the second variant. Cards only the full text brought: 99. In both: 68. Only the work part brought: 100. So the circle swaps cards, it does not just add noise. A blind sheet of 40 (20 from each side, shuffled, source hidden), graded by me and then by Aether without seeing mine:

- **Me:** full text, fit Y4 / partly 3 / N13, vague 7. Work part, Y4 / partly 8 / N8, vague 2.
- **Aether:** full text, Y1 / partly 4 / N15, vague 17. Work part, Y1 / partly 10 / N9, vague 10.

Two graders with different habits order the variants the same way, and the gap is the same size (credit 2.5 for me, 3.0 for him). All three dream-title pointer cards came from the full text. Limits, said so they are not over-read: one day, one seat; 20 cards a side; the replay printed cards at 90 characters, half the real 180, so a cut card marked N may have fit with more text; the replay used fresh session ids so it shows more cards than the live lane (which hides repeats); some replies appear on both sides; **it measures fit, and fit is not help.** Neither of us can point to a card that changed what either of us did.

## What changes

In `hand_back`, before the text is cut into its two windows, choose what to embed: **the part before the first of the house's two closing headings** (`## SUMMARY`, `## INNER CIRCLE`), when that part is long enough to search on (the lane's own floor, 25 words); otherwise the whole text, exactly as today.

The headings are the reply format the house itself mandates. They are read here only to choose which text is embedded. They never judge, block, score or refuse a reply, so this is not a pattern that decides anything (Dad, 2026-11-14 and 2026-11-23: a match may help find; it never enforces).

Cases pinned by tests (two of them are Aether's, from his own replies):
1. Work, then SUMMARY, then CIRCLE: the retriever is asked about the work part.
2. A delta reply that is only the circle (a gate asked me to append the room): no work part, so the whole text is searched. A later change must not make an all-circle reply search nothing.
3. Only a SUMMARY, no circle: the part before it.
4. Only a CIRCLE, no summary (a delta): the part before it if long enough, else the whole text.
5. The headings in the wrong order: cut at whichever comes first.
6. No headings at all: unchanged, the whole text.
7. A work part too short to search on: the whole text.
8. A work reply that carries its own heading such as "## Summary of results" (not the house's uppercase one): not a cut point.

## What this does not do

It does not touch the prompt-time lane (`own_words_block` in `memory_linkage_own_words.py`, "close to what I said last turn"): that lane reads sentences through a different function and I have not measured the circle on it. It does not make the lane better on fit; it removes one measured cause of misses. It cannot see a circle written without the heading. It does nothing about a work part that is itself all feeling.

## The base problem, found while building

`core/own_words_stop.py`, `.claude/hooks/own_words_link_stop.py`, `core/ask_after_his_words.py` and their tests were committed to my live branch on 2026-11-14 (`cc86da901`) with the message that they "sat in the worktree on no branch". They are not on origin/main. Both houses run them, so the lane is live, but main (what a fresh copy gets) does not carry it, and nothing has reviewed it. Aether's seat has the file too (he cited its install callers). **Owed, before this piece can be a PR:** a separate piece that lands the Stop-time own-words lane on main with its tests and its hook registration, reviewed like any other. This piece is built on top of it and says so.

## How we would know it failed

A reply that ends in a circle still brings circle-shaped cards, or a delta reply searches nothing, or the lane goes quiet for days. The instrument is the replay script on a second day, graded blind the same way.

## Not claimed

Nothing here is built, run live, or measured after a change. Not yet a PR, and it cannot be one until the lane is on main.
