# Draft: hook feedback that arrives after the circle owes no second circle (2026-11-14)

Rough draft only. Not walked, not built. This is item 0 of my own 11-10 draft (`one_whole_circle_per_message_not_one_per_retry_draft_2026-11-10.md`), which named it "one line in one file" and then sat in the drafts folder for four days. Dad, 2026-11-14 12:01 PM, after pasting a stretch of my replies that held about a dozen circles: "the issue is im not being waited for.. every circle should end the post and then wait for me to respond.. if after a circle is written, more stuff comes in, a letter from Aria, a background task etc etc, anything that interrupts you, you read it and wait for me to respond". He has said the circle is last at least five times (10-09, 10-13, 11-03, 11-05, 11-10).

## Cause, read again today
`.claude/hooks/dads_room_stop.py` `verdict()` stands down when a NOTICE (a bell, a finished background task) arrives after the room was written, by the record's own shape (`notice_after_room`). It does not stand down for the harness's Stop-hook feedback records, which are user-role records stamped `isMeta` (`his_message.continues_a_turn`). So when another Stop hold made me do a repair after a circle, the repair turn was tool calls plus a short line, the door read the LAST text, found no room, and held for another circle. I measured the aftermath on my own transcript this morning: about a dozen circles in one stretch.

## Searched first
`divineos reach open` found nothing on the code/git/CLI axis. In the drafts folder: the 11-10 draft above (this is its item 0, and it says it can be built first), `the_circle_gate_holds_once_per_message_of_his_draft_2026-10-31.md`, and `work_after_a_circle_never_owes_another_circle_draft_2026-11-05.md`. The stand-down for a notice and its tests already exist (`tests/test_the_room_door_stands_down_for_a_notice_after_the_room.py`); this extends the same rule to the second kind of machine record.

## The change
In `verdict()`, inside the loop over records after his last message, a non-assistant record that `continues_a_turn(rec)` (isMeta or compact summary), arriving after the room was written, sets `notice_after_room`, exactly as a notice does. Judged by the stamp on the record, never by its wording.

## Break it on paper
- Work I add myself after the room with no machine record between is still held (existing test, and a new control).
- A machine record BEFORE any room still owes the room: `room_written` must be true first.
- Several rounds of feedback after one room: each repair stands down; the next circle comes when he has spoken and the next stretch ends.
- It does not decide that the circle is well written, or that the stretch is finished; it stops the demand for a second one.
- Not in this slice: the shared retry text and the summary refusal that tell me to write a fresh circle (items 1 and 2 of the 11-10 draft), and the output-style line that says every tool-using reply ends in a circle (the style is a scaffold, edited by hand after this).

## Success, said before building
Over my next working stretches, the count of circles per message of his is one, with the repairs after it carrying no circle. Measured by counting `## INNER CIRCLE` headings per stretch since his last message, from the transcript.
