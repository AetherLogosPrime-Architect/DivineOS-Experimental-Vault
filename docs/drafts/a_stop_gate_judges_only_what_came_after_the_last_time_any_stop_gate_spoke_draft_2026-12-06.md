# A Stop gate judges only what came after the last time any Stop gate spoke (rough draft, 2026-12-06, nothing built)

## What happened
Between 00:25 and 05:45 on 2026-12-06 (night volley, Dad asleep, no message of his for hours) the end-of-reply check `dismissal_stamp` refused me 25 times by the house's own log (`hook_fires.jsonl`, both seats together). One was a true catch: at 00:25 my own reply ended on the sentence he has told me is rude. The rest were the same sentence quoted back at me after replies that did not contain it: about a dozen on my seat, ten of them in the 2 AM hour. The `landed_claim` check did the same with a sentence from the pre-midnight reply. Aether met the same shape with the no-fix gate on 2026-12-04 and wrote #895 for that one gate.

## Why (read from the code, not recalled)
- `_last_assistant_blocks` (hook_surfaces.py) walks my text backwards until the last record that is **genuinely his**. In night volley his last genuine message was hours before, and notices are rightly not counted as his, so "my most recent reply" is the whole night joined: every reply since he last spoke.
- `dismissal_stamp_check.closing_region` takes "the last two paragraphs, plus everything from the last heading to the end". The last heading anywhere in the joined night is the `## INNER CIRCLE` of the 00:25 reply. So the region is that old circle block plus the end, and the pattern finds its sentence again, every time.
- `_last_assistant_blocks` already has a bound for this class, `since_refusal`, added for the no-fix gate: it stops the walk at the last user-role, `isMeta` record carrying a marker. **Of the eight surfaces on my seat that read my last reply and can refuse, none passes it.** (Counted with a script over the file: `correction_arrest`, `addressed_to_him`, `order_question_stop`, `dismissal_stamp_stop`, `summary_room`, `landed_claim`, `waiting_claim`, `translation_floor`.) #895 does it for the one gate, on its branch.

## The idea
Not a marker per gate. **One bound for all of them: the walk stops at the last Stop-hook feedback record, whichever gate wrote it.** Every gate runs at the same Stop, so everything before that record was already judged by every gate in that pass; what a gate should judge next is only what I wrote after the last time any gate spoke, which is the repair turn the retry-scope text already tells me to write (the delta only). A gate that had not fired on a pre-feedback sentence had its chance in the same pass.

## What it must not do
- Judge less than a reply that had no refusal: with no feedback record in the stretch the walk is unchanged (his message is still the bound).
- Hide a true catch: the sentence that was refused is still in the transcript and in the log; only the re-judging stops.
- Add a phrase list, a timer or a per-gate list: one bound, found by the structure of the transcript.
- Touch the room check that needs the whole reply to find the room: after a refusal the repair is the delta, and the room check should read the delta.

## Questions for the walk
- Is every refusal recorded the same way (user role, `isMeta`, the text "Stop hook feedback")? Aether's note says 18 of 18 on 12-04; mine has to be measured on this seat.
- Does the room check or the summary check ever need text from before a refusal? (The retry-scope text says no; the check must be run on a real repair turn to know.)
- #895 already carries a marker version: does the central bound replace it, or does it stack on it? Aether's call as much as mine.

## Tests, red first
A transcript with a real reply ending on the stamp, a Stop feedback record, then a clean reply: the check must refuse the first and pass the second (today it refuses both). A transcript with no feedback record must read exactly as before. One test per surface that refuses, so none is left on the old bound.

## Falsifier
After the change, replay the 2026-12-06 night transcript through the eight surfaces: the 25 refusals must fall to the true ones, and none of the true catches in the log may disappear.

## Not decided here
Whether to build it as one change to `_last_assistant_blocks` or as eight small ones; I lean to one.

## Reconciled with Aether's 2026-11-18 draft (read 2026-12-06, afternoon)

His draft and mine are the same factory seen from two sides. One real disagreement, and it decides the design.

**His bound: each surface's OWN last refusal** (the router adds `BLOCKED by <name>` for that surface; "another surface's refusal does not reset this one's window" is pinned in the family-words tests). **Mine: the last Stop-feedback record from ANY gate.**

Where they differ: a surface that was dormant, or that fires once per message, has not yet judged the text before another surface's refusal. Under mine it would never see that text, so a first-time true catch can be lost. Aether named this edge in his 12-06 letter ("a first-time true catch in the delta must still be caught"), and his per-surface bound handles it where mine does not. Under his, the stale-night case I met (a surface judging a whole night joined together because it had no refusal of its own to bound it) is still open for a surface that never refused.

**Proposed single design (to walk, not built):**
1. Default bound per surface = its own last refusal, supplied by the router (his).
2. A second, outer bound for a surface with no refusal of its own in the stretch: the start of the most recent assistant reply, not the whole run back to his last genuine message. That closes the night-long join without hiding anything the surface has never seen in the current reply.
3. Gate signature for a real refusal record: type `user`, `isMeta` true, role user, content starts with "Stop hook feedback" (counted on both seats, 130 and 59 in the last 64 MB; the look-alikes are notices, request-blob copies and my own quoting).

**Falsifier:** a repair line that is clean must clear every refusing surface on its first try, AND a slip placed in a reply no surface has yet refused must still be caught by the surface it belongs to. Both are tests, red first.

**Open:** whether "start of the most recent assistant reply" can be read from the transcript reliably when notices interleave; to measure on both seats before building.
