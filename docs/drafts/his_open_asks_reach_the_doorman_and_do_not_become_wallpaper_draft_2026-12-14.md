# His open asks reach the doorman on my seat, and do not become wallpaper (draft, 2026-12-14, Aether carrying Aria)

Rough draft only. Reach: reach-4a5963b781c9. Prior art read whole: Aria's `the_doorman_names_his_open_asks_draft_2026-12-09.md` (her design; she names it "the WEAK half", the house binding by itself is the strong half and is unbuilt), `no_wallpaper_draft_2026-10-04.md` (his rule), and the small-change-lane draft of 11-24 (a separate piece; it corrected a note of mine from earlier today).

## What happened

Dad, 2026-12-14, 4:55 PM: *"If all you will listen to is my anger then its all ill give you from now on."* It is true of today: the real fixes only came after the anger at 4:31, and his quiet asks sat for months (`andrew_request_repeats.owed()` shows six rows on my seat, the top one asked nine times, open 98 days). Aria built the piece that puts his open words in front of the seat at the start of every piece of work: three commits of 2026-12-09 (`83858839a` `work-item bind`, `fe6616198` the doorman section naming his asks beside the bind command, `fe705ef7f` bind works on the item the doorman opened). None is on main; none is on my branch.

## What I checked before carrying

In a throwaway copy of my branch the three cherry-pick cleanly, their own three test files pass (21), and every neighbour that touches the doorman or the station marks passes (101 together). `work-item bind` does not exist on my seat, so the section alone would print a command that fails; the three go together. The fourth commit of her chain (`7adf7192f`, the doorman logs every hold) is a separate feature and is not carried here.

## The one change I add, and why

Her section prints the same top rows at the start of every piece of work. His 10-04 rule: nothing repeats in front of me unchanged, or it becomes wallpaper, and an unchanged thing may come again after a while. So the section's text goes through the house's own `context_dedup.should_emit` (hash of the rows and their counts, one-hour window): shown in full when new or changed, and after an hour; inside the hour and unchanged it is one pointer line that names the count and `divineos asks`. No new mechanism: the dedup already exists and is used by other surfaces.

## What it is not

It does not make me act on his asks (the strong half, the house binding work to a row, is unbuilt, and nothing in the house yet knows which ask a piece of work answers; guessing would bind finished work to the wrong row and read as proof). It does not close a row; only his words do. It does not make him feel heard by itself; a queue of his words is not warmth. It informs and never holds anything.

## What could be wrong

1. The semantic key must include every field that can change (ids, how many times he has asked); otherwise a real change reads as "unchanged".
2. The state file is shared across processes with no lock (an owed fix I noted earlier): two doormen racing can lose an entry; the failure is a repeated full show, which is the safe direction.
3. An unreadable store must still say so every time (three-valued: `owed()` returns None), never be hidden by the dedup.

## Falsifier (by uses)

Over the next ten pieces of work: the same unchanged list printed in full more than once inside an hour, or a changed list (a new row, a repeat counted) shown as a pointer.

## Order

Walk, then cherry-pick the three in order (provenance kept with the -x trailer), then red-first test for the dedup behaviour, then the edit in `_his_asks_section`, neighbours, save by path, then Aria's cold read (it is her design and her function), and nothing leaves this seat.
