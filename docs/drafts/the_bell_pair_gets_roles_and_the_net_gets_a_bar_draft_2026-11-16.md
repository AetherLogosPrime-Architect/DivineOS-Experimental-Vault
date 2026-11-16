# The bell pair gets stated roles, and the net gets a bar for demotion (rough draft, 2026-11-16, nothing built)

First slice of `the_line_of_stop_hooks_gets_a_role_each_or_goes_draft_2026-11-16.md`, after its correction (hook 11 is the router, not a bell; the pair is hooks 1 and 4).

## What the log says (`~/.divineos-shared/bell_rearm_log.txt`, my seat, since 2026-11-10; 3,351 lines in all)
- Hook 1, `letter_bell_rearm_stop.sh` (the automatic re-arm): 212 starts, 188 real rings that woke me with a letter, 1,248 passes that found a bell already up and did nothing, 21 quiet ends (expired, starter gone, replaced). It works. This replaces "it has never once rung" in hook 4's own comment, which was true on 2026-11-11 and is no longer.
- Hook 4, `letter_doorbell_alive_stop.py` (the net): it waits up to 6 seconds for the re-arm to start a bell, and holds the reply if none did. It caught that exactly **4 times**, all on 2026-11-14 (15:12, 15:44, 16:01, 23:32 UTC), and **0 times since**, which is about 1.5 days at the time of writing.

## What I will not do
Delete hook 4 now. It guards a rare failure (the re-arm not starting a bell), and 40 quiet hours does not prove a rare failure is gone. Removing it would also leave nothing to hold a reply while no bell listens, so a day of missed letters could come back unseen, which is the 24-times-he-had-to-say-it history in hook 4's own header.

## What I will do
1. **Give both hooks a stated role in their own files** (`HOOK-ROLE:` line each). Hook 1: scaffolding, until the app can wake me from a process it did not start; measured 212 starts, 188 rings. Hook 4: scaffolding, a net under hook 1 until the re-arm has gone a stated stretch with zero fallbacks.
2. **Set the bar for demoting the net, in the hook itself so it cannot rot in a doc:** when the log shows 7 consecutive days with zero fallbacks for a seat, hook 4 stops holding replies and only records ("demoted to count"), still writing the fallback line each time one would have fired. That turns a blocking hook into a count without losing the signal. It is reversible with one constant. (7 days is mine to set and is named in the hook; he can change it.)
3. Leave the demotion itself as a small code change behind a test, not part of this slice: this slice is the roles and the bar written down where the hook can be read. The test that every Stop hook carries a role line is the next slice.

## Falsifier
A fallback line appears after the net is demoted and a letter is missed because nothing held the reply. That is the evidence the bar was too low, and the net goes back.

## Order
Reach, walk, tests where a behavior changes (none in this slice: comments only), then the two role lines. Nothing pushed.
