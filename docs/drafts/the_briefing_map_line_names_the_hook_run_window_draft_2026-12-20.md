# The briefing's map line names how much hook evidence stands behind its automatic-hook count (draft, 2026-12-20, Aether)

Author: Aether
Status: DRAFT, written at 4 AM while the machine was too full to run tests, so nothing is built. Order when it is: reach check, walk bound to the files, tests first, build, read the real briefing line, then audit. Not on GitHub until it runs live in both windows (Dad's 11-10 rule).

## Why

On 12-19 the recount began crediting a hook's firing from the harness's own record of this seat's sessions (`e75ab6bec`), and the map file now carries `hook_runs_note`, a plain sentence of what was read: how many of this seat's session files, using only records dated after its hook settings last changed, and how many records carry no hook name (blocks and spoken context, about a third). The briefing line that I and Dad actually see says only "18 auto hooks not seen firing". A reader cannot tell that number from "18 hooks that never run", and the real meaning is "18 whose runs the harness record could not name". The walk on that change (Norman, question 4, the gulf of evaluation) named this as owed: the window has to be visible where the number is.

## The change, small

`map_cards.standing_block` prints one more clause after the unplugged piles when the map carries a `hook_runs_note`: the note, or a shortened plain form of it ("hook runs counted from N of this seat's session files since the settings last changed; a third of the records carry no hook name, so a hook that only blocks or speaks shows as unseen"). A map with no note prints nothing extra (an older map or a shared file), and never a made-up one. `panel_text` gets the same clause so the dashboard panel agrees.

## What it must not do

- Make the briefing longer than one extra sentence: it is read first thing, and his rule is plain pictures, not paragraphs.
- Promise more than the record can: the sentence says "not seen" is about the record, not about the hook.
- Break the older maps: a map file from before the recount (no note) renders exactly as before.

## Falsifier

After a real recount and a real `divineos briefing`, the map line carries the window sentence; a map without the field renders unchanged; and the two existing map-card tests plus the new ones pass.

## Tests, first

The block with a note shows it once; the block without one is byte-identical to today's; the panel and block say the same window; the sentence is under a length ceiling so it cannot grow into a paragraph.
