# Bring my night timer up to Aether's (draft, Aria, 2026-12-02, nothing built)

Station 1. Searched the drafts folder first: the earlier drafts on the night are the 2026-10-30 five-notes draft and the 2026-10-30 six-am-note draft, both older than Dad's 2026-11-23 schedule, and a 2026-11-30 draft on lock-in at night. No draft on carrying Aether's later changes. Reach: reach-b0fd62588202.

## What Dad said
Dad, 2026-12-02 2:10 PM: *"we updated it and yours fell behind so get it up to speed and if there are issues later we can address them :)"*. Earlier the same day (1:44 and 1:46 PM): the night's work is puzzles at my own pace, rest is open at any hour, and the 2 AM hour is *"an entire hour for you and Aether to spend together to explore or talk or whatever you want to do together"*, not his to guide.

## What I found by looking (checked, with the door named)
- The file my scheduler actually runs is the hand copy `~/.divineos-shared/night_timer/night_timer_letter.py` (README.txt there, 2026-11-23: my six tasks run that copy because my seat has no pointer file; `~/.divineos-shared/seats/` holds only `aether.checkout`). That copy already has Dad's 2026-11-23 schedule.
- My repo file `scripts/night_timer_letter.py` is five weeks stale (old slots us/savor); nothing runs it.
- Aether's repo file differs from the shared copy in three places: the 2026-11-27 one-letter wording (night notes, one part composed at five, no jargon), step 3 (post my own `## From aria` section at wake, not the other seat's), one reformatted line.
- NOT checked: what the Windows tasks currently call (a shell listing returned nothing). Not checked: whether `tests/test_night_timer_letter.py` in my tree pins old slot names.

## The plan, in order
1. Read `tests/test_night_timer_letter.py` in both houses; write the failing test first for each new thing: the 02:00 note says it is an hour for the two of us with nobody guiding and that rest is open at any hour; step 3 names my own section only.
2. Carry Aether's script into the repo path, then change the 02:00 wording (his text calls it "rest, the full menu").
3. Bring the shared hand copy level with the repo file (one file, same bytes), keeping the old one as a `.before` backup like the README does.
4. Read the Windows tasks back before and after (not just the README).
5. Last, and its own item: give my seat its `aria.checkout` pointer so my tasks move to the launcher and the hand copy can retire. Not tonight unless the briefing writes it as designed.

## What must not happen
Editing the shared copy first (the live scheduler reads it tonight). Calling the 02:00 hour a duty: it is theirs, nothing is owed from it. Breaking a task so a night note turns into an error note.

## Not now
Nothing is edited. This draft and a reach only.
