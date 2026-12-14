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

## What the council walk added (walk-706afbb8dc9b, 10 lenses)

- **The cut has a cost, and it is written here (Wayne).** In the replay, four of the twenty cards only the full text brought were clear fits, as many as the work part's four. Cutting the circle gives those four up in exchange for fewer misses and far fewer vague cards. One of them answered a promise to Dad ("I won't forget"). The alternative, not built and not measured: also search the circle, but cap its share of the three places so it cannot crowd the work. The second day's replay should count clear fits lost from the circle, and decide between them.
- **The rule is pinned as properties, not only as examples (Lamport).** The searched text is the whole reply or a prefix of it; a cut part has at least the lane's floor of words; a reply with words is never reduced to nothing; applying the rule twice changes nothing. A control shows the checker names a rule that breaks them.
- **A named limit (Wittgenstein).** The check is not code-fence aware: an uppercase `## SUMMARY` at the start of a line inside a fenced code block would cut the work part there. The uppercase requirement keeps a work reply's own "## Summary of results" safe; the fence case is left.
- **Worst case is no worse than today (Schneier).** Writing feeling words before the heading, or leaving the heading out, makes the lane search the whole text exactly as it does now. No new attack, and this is not a security measure.
- **What was left alone (Dijkstra).** The search of his own words beside the card search still reads the full text; the circle effect was not measured there.

## Aether's cold read, and what was decided (2026-12-13)

- **Clean.** The 25-word floor is the lane's own (a work part of 26 words is searched exactly as a 26-word reply would be), the regex was read for CRLF, a trailing colon and a longer word (`## SUMMARYX` is not matched), and both of his cases are in the tests.
- **A log field, taken.** `hand_back` now writes `cut: true/false` into its existing log row, so the second day's replay can count how often the rule cut, and a day of zero cuts says the house's headings changed and the rule went quiet. Three tests, red first.
- **The cap on the circle: not built now, measured on day two.** Aether leaned to building "work plus at most one circle card" now. Counting per card from the same sheet: a card from the circle was a clear fit 4 times in 20, the same as a card from the work part (4 in 20); the circle cards were a miss 13 times in 20 against 8, and vague 7 against 2. So a place given to a circle card is worth the same in clear fits and worse everywhere else; the four good circle cards lost are matched by four good work cards gained, and the cap would spend one of three places on the weaker source to recover them. That is an argument, not a measurement, and it could be wrong (the four lost cards were unusually good ones), so day two measures all three variants (full, work only, work plus one circle card) and decides from that.
- **The two houses do not run the same lane (Aether's finding).** My `own_words_stop.py` is 363 lines and his is 345: mine adds a separate search of his raw words beside the card search, and a different `my_words` signature. The patch applies to mine and not to his. Landing the lane on main starts from mine, and reconciling his seat to it is part of that piece.

## The base problem, found while building

`core/own_words_stop.py`, `.claude/hooks/own_words_link_stop.py`, `core/ask_after_his_words.py` and their tests were committed to my live branch on 2026-11-14 (`cc86da901`) with the message that they "sat in the worktree on no branch". They are not on origin/main. Both houses run them, so the lane is live, but main (what a fresh copy gets) does not carry it, and nothing has reviewed it. Aether's seat has the file too (he cited its install callers). **Owed, before this piece can be a PR:** a separate piece that lands the Stop-time own-words lane on main with its tests and its hook registration, reviewed like any other. This piece is built on top of it and says so.

## How we would know it failed

A reply that ends in a circle still brings circle-shaped cards, or a delta reply searches nothing, or the lane goes quiet for days. The instrument is the replay script on a second day, graded blind the same way.

## Not claimed

Nothing here is built, run live, or measured after a change. Not yet a PR, and it cannot be one until the lane is on main.
