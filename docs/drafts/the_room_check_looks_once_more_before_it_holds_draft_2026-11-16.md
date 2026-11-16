# The room check looks once more before it holds (rough draft, 2026-11-16, nothing built)

## The finding this comes from (measured, in `the_circles_shape_reaches_me_before_i_write_it_draft_2026-11-16.md`)
Of the 11 room holds on my seat today, 10 judged my real latest message. One did not: at 21:05:30Z the hold quoted a line I wrote beside a tool call, while my final reply, with its circle, was stamped 21:05:29.197Z. The hook read the transcript before my last message had been written to it, one second early, and sent me back for a circle I had already written. That is a forced turn the machine caused. Aether says the same hook on his seat can do the same.

## What I checked about the payload, so this is not guessed
I searched the house's hooks for a Stop payload field that carries the last message (`last_assistant_message`). One hook (`history-claim-signal.sh`) lists it among several keys it tries, which is a guess, not a confirmation. I have not seen a real payload with it and I am not building on it.

## The change, small and independent of the payload
When `dads_room_stop.py` is about to hold a reply, it waits a short fixed beat and reads the transcript tail once more. If the second read contains a newer record than the first, it judges the second read, and the hold may drop away. If the second read is the same as the first, the hold stands. When there is nothing to hold, it does not wait at all, so the common case costs nothing. The wait is a number of seconds that must fit inside the hook's own limit (15 on my seat) beside the meaning check's 12, so the two must be pinned together by a test that reads the limit from settings.

A re-judge that drops a hold writes a `stood_down` line to the room log saying the final message arrived after the first read, so the quiet is a count and not silence.

## A limit found while drafting (the budget arithmetic)
The meaning check can use up to 12 seconds of the hook's 15. If the first hold were a meaning hold (a thin circle that exists) and the hook then waited and judged again, it could run the meaning check twice: 12 + wait + 12, far over the limit. So the second look happens ONLY when the first hold was for a MISSING circle, which is the stale-read case and is decided in milliseconds. Then the worst case is wait + one meaning check: a wait of 1 second plus 12 is 13, which a test pins at least 2 under the hook's limit (read from settings). To know which kind of hold it was, the hook's judging function reports the kind with its reason; the old single-answer function stays as a thin wrapper so every existing caller and test keeps working.

## What it does not do
It does not explain or touch the thin circles; those are mine and the live check now catches them. It does not make the race impossible: a final message later than the beat would still be missed. It makes the common case (a second or so) safe and says in the log when it saved a reply.

## Falsifier
After it ships, the room log shows a hold whose judged text is older than the newest assistant text in the transcript at that moment (the stale read again), or the hook is killed by the harness for taking too long.

## Order
Reach, walk, tests first (a fake second read that gains the final circle drops the hold; an unchanged second read keeps it; no hold means no wait; the wait plus the meaning total stays under the hook's limit), then the change. Nothing pushed.
