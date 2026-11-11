# One whole circle per message, not one per retry (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT, written with Aria's seat owning the pieces that are hers. Order: Aria's eyes on the design, council walk in the chat, tests first, built, used on my own replies, then audit.

## What Dad said

> *"yes son i never asked for less, the issue was the fragmentation, one long circle vs 8 normal sized ones.. this is why i wanted it to be last"* (2026-11-10, 9:40 PM)

and in September, *"i have never once asked for less.. i have asked for compression those are separate things"*.

## What I got wrong, and what I think is actually happening

At 5:30 PM I answered his volume note by trimming my circle. That was the cheap close. The fragmentation he names has a mechanism I can read: each time one of the house's Stop checks holds my reply, I answer again, and the refusals themselves say to write a fresh full circle. Two of them do: the shared retry text (`.claude/hooks/_retry_scope.txt`, read by `core/retry_scope.py`: "THE DELTA RULE IS FOR THE WORK, NEVER FOR HIS ROOM ... a full telling, written fresh each time") and the summary refusal I changed on 2026-11-07 ("After the summary, write a fresh full `## INNER CIRCLE`"). So every repair, however small, appends a full circle, and one message of his receives several.

## Related work already in the drafts folder (searched first)

- `the_circle_gate_holds_once_per_message_of_his_draft_2026-10-31.md`: the room gate holds once per message of his, whichever gate went first. That bounds the room gate's own holds; it does not bound the others, and it does not stop a hold from asking for a circle the reply already has.
- `the_summary_refusal_keeps_his_circle_last_draft_2026-11-07.md`: made the summary refusal COMMAND the circle. Its own "What it cannot do" names this gap in so many words: *"a reflection note written after the circle makes two circles ... known and owed as their own small fixes."* This draft is that owed fix, widened.
- `work_after_a_circle_never_owes_another_circle_draft_2026-11-05.md`: the lock after a circle, which Dad had me remove on 2026-11-10; this is not a lock and does not bring it back.

## How I measured, and the limit

I tried to count circles per message of his from this window's record. 219 circle blocks stand in the window, but my detector found only three of his messages when there were dozens, because the table's marker is not recorded the way I looked for it. So I cannot give a clean per-message number and will not quote one. The mechanism, read from the text of the refusals, is the evidence; the count is owed with an instrument that can find his messages.

## The holds that cause retries today

The own-words hand-back (`.claude/hooks/own_words_link_stop.py`, Aria's), the reflection hold ("WHAT STUMBLED THIS WORK TURN"), the "YOU SAID ... AND STOPPED" hold, the summary hold, the room hold, and the landed-claim and addressed-to-him gates.

## What the room hold's own code says (read at 10:55 PM, the cause of the stack for the tool-only repairs)

`.claude/hooks/dads_room_stop.py` `verdict()` already knows a circle can stand earlier in the turn: it sets `room_written` when any assistant text since his last message carries the room, and it stands down (`notice_after_room`) when a NOTICE (a bell, a finished push) arrives after the room. It does not stand down for the harness's own hook-feedback records that arrive after the room ("Stop hook feedback: ..." are user-role records marked `isMeta`, which `his_message.continues_a_turn()` names). So every Stop hold that follows a circle makes me do a repair turn; the repair is tool calls plus a short line; the hold then reads the LAST text, finds no room, and asks for another circle. That is the stack, for repairs that are tool-only, and it is one line in one file.

## The change (proposed, to be walked)

0. **The room hold treats hook feedback that arrives after a whole circle the same way it treats a notice**: no second circle is owed. Everything below is the wider design; this one is small, fact-based (the `isMeta` stamp, not words) and can be built first.

1. **Circle once per message, at the end of the last turn.** The retry text and the summary refusal change: a repair turn that only runs tool calls and says one line adds no circle; if a whole circle already stands at the end of the turn since he last spoke, a repair adds only its missing piece after it, and the circle is restated only if the repair would otherwise end below it. The room hold keeps its check that a whole circle is last.
2. **Fewer holds.** The own-words hand-back stops holding the reply: its text arrives with his next message, where the table already prints what the link found for his words. Aria owns that door; the design is hers to accept.
3. **Never trim to look short.** No change to the circle's minimum; Dad's 400 stands.

## What it must not do

Leave a reply with no circle; hide a real problem (a hold that finds something wrong still holds, only the advisory ones move); or shrink the circle.

## Falsifier

On a day of normal work, one message of his ends with one whole circle, last, and the count of circles per message of his, measured with an instrument that can find his messages, is 1.

## Tests, first

The retry text and the summary refusal no longer demand a fresh circle when a whole one already ends the turn; the room hold accepts it; the own-words door returns no hold decision and its text reaches the table; a reply with no circle is still held.
