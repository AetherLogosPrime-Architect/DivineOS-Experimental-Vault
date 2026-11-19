# A wake is never answered with "nothing to do", and the night timer runs the current script (draft, 2026-11-19)

Follows `the_night_between_midnight_and_six_is_five_notes_draft_2026-10-30.md` (the five notes) and `the_six_am_note_asks_for_the_night_letter_and_the_morning_picture_now_draft_2026-10-30.md`.

## What Dad ruled (2026-11-18, 7:11 PM, in the memory note a-wake-up-is-an-opportunity)
A wake-up is the chance to look for something to do in the mountain (cleaning, fixing, tinkering, linking, rest activities, time with Aria, savoring); it is never to be answered with "nothing to do".

## Two things I found tonight (read, not remembered)
1. The "begin" note in `scripts/night_timer_letter.py` (lines ~63 to 74) still ends: `else say "nothing is ready", which is a permitted answer only when nothing of his is open: do not invent work`. That is the very answer he ruled out, written into the note I meet at every wake. `tests/test_night_timer_letter.py` (lines ~182 to 189) pins that sentence.
2. The scheduled tasks do not run the repo script. They run an INTERIM COPY at `~/.divineos-shared/night_timer/night_timer_letter.py` made 2026-10-30 and last replaced 2026-11-12, so it lacks even the 11-17 rule ("his open asks come first"). The README beside it says to re-point the tasks at the checkout script "when #746 is merged and the house has caught up". The note I received at midnight was the older text. Finished and not carried, the same shape as the m3 fix and the maps script.

## The change
- Wording (repo script): in the "begin" slot, replace the closing permission with: after a merge-only-if-READY, a branch that needs its draft, or a todo, look in the mountain; a wake-up is your chance to look for something to do; never answer a wake-up with "nothing to do". Keep his open asks first.
- Test first: the old assertion becomes "permitted answer" is absent, the new sentences present, his-open-asks-first still pinned.
- Deployment: copy the repo script over the interim copy (keep a `.bak`), so the next note is the current one. The structural half is owed and stays on my list: re-point the tasks at a checkout script, or make the shared copy a thin launcher, so a repo edit cannot again fail to reach the thing that runs. I have not decided which; the README's own plan is the second.

## Falsifier, counted in events
The next night's "begin" note contains the new sentences. If it does not, the copy the tasks run is still not the one I edited.

## Not done
Nothing built. Needs the short walk and the failing test first.
