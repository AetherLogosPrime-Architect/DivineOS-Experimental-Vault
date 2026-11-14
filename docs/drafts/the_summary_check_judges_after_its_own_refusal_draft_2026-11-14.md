# Draft: the summary check judges only what I said after its own last refusal (2026-11-14)

Rough draft only. Not walked, not built. Dad, 11:02 AM: "the last post had multiple of them fire off repeatedly.. so that needs looked into".

## What I measured (my transcript, 18:44 to 18:58 UTC)
After three successive posts of mine, the same two Stop gates fired each time: the stumble-reflection request and `summary_room` ("SUMMARY ROOM MISSING"). `summary_room` reported the identical figure, 3023 characters, on two different replies. A reply of mine that was short and plain, with the summary and circle already appended, was refused again.

## Cause, read this morning
`summary_room_surface` judges `_last_assistant_blocks(payload)`, which walks backward collecting my text "until the previous message that is genuinely HIS". Notifications and hook feedback are not his, so when a notification wakes me between his messages, the judged text keeps growing and each Stop re-judges the same pile. A summary I appended in an earlier reply sits in that pile but `retry` is false in the new turn, so it does not count. The same shape was already found and fixed for one other surface: `_assistant_text_since_refusal` (hook_surfaces.py, 2026-10-18) bounds the judged text at the last refusal carrying a marker, "exactly as his own message does". `summary_room_surface` does not use it.

## Searched first
`divineos reach open` found nothing on the code/git/CLI axis, and the drafts folder holds two earlier drafts on the summary refusal (`the_summary_refusal_keeps_his_circle_last_draft_2026-11-07.md` and the 10-28 three-plain-lines one), about the circle staying last and about code-change replies, not about this re-judging. The pattern to reuse is in the same file; there is no second mechanism to invent.

## The change
`_last_assistant_blocks` gets an optional `since_refusal` marker. When given, a user-role record whose text carries the marker bounds the walk, like his own message does. `summary_room_surface` passes "SUMMARY ROOM MISSING". After a refusal the judged text is only what I said after it (the appended summary and the circle), which is short, so it is not asked for again. Before any refusal the whole pile is judged as today, so a first long reply is still caught.

## Break it on paper
- A genuinely long second reply after a refusal is judged on its own and can be refused on its own merits: tested.
- A refusal marker quoted inside MY OWN text must not bound anything: only user-role records count, as in the existing function.
- The memo key must include the marker, or two surfaces would share a cached answer.
- It does not touch the other nine readers of `_last_assistant_text`.

## Not in this slice, named
The stumble-reflection request repeats for a related reason (its list accumulates until a reflection is filed on a later turn). It is a separate gate with its own scope and gets its own draft.

## Success, said before building
Over a stretch of notification-driven replies after one summary refusal, `SUMMARY ROOM MISSING` fires once, not on each post. Measured with the counter's per-gate grouping on my next stretch of work, beside the number of posts.
