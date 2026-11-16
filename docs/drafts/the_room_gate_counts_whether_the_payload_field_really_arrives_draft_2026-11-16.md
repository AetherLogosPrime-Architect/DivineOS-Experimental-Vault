# The room gate counts whether the payload field really arrives (rough draft, 2026-11-16)

The fix in e789ac217 rests on a docs reading: the Stop payload carries `last_assistant_message`. I have not seen it arrive on this seat, and a fix resting on an unseen field can sit there doing nothing while I tell Dad the race is cured. Aria's seat added a count for exactly this: when the gate holds, write one row, `room / payload`, saying `used` (the field was a non-empty string and equals the transcript's last text), `different` (the field was there and the transcript's last text was something else, which is the race caught), or `absent` (no usable field, so the transcript was judged).

The change is one log row inside the block the earlier walk covered: capture the transcript's last text before the field replaces it, and when the gate holds, record which of the three it was. Nothing is judged differently. After a run of holds, the counts say whether the field is really delivered; until then I do not say the race is cured.

Falsifier: all rows read `absent` over a run of holds, meaning the field is not delivered on this version and the fix does nothing here.
