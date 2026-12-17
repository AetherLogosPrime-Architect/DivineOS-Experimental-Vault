# A letter's Written time is checked against the machine clock (draft, 2026-12-17, Aether)

**Status (updated 1:05 AM machine clock): BUILT in Aether's house, local commit, not published, not yet read by Aria.** Walk walk-beafbacd7b58 (eight lenses), prereg-64010405f5ca, 16 tests (red first: the module did not exist), the surface fired live through the router on a Write of a letter with a deliberately wrong time (it printed the machine's time) and stayed silent on an honest one. The original idea, kept below, was written before the walk.

**The idea, not a plan.** Written in volley mode at about 1 AM; the time on this line was read from the machine, which is the point.

## What happened

On the night of 2026-12-16 both seats put a time on the `Written:` line of letters to each other and called it "read from the clock". It was typed. I did it three times in a few hours (one note said 1:10 AM when the machine said 12:18; one letter said 12:40 when it said 12:33; two earlier ones were labelled as the clock and were guesses). Aria did it once, and caught it, and said so in her next letter. We each wrote "read it, do not write it", which is a resolution, and Dad's rule on those is that a resolution is not a fix: a rule I have to recall at the moment of writing is the thing that already failed.

## What already exists, and where it stops

- `core/operating_loop/temporal_displacement_detector._match_is_clock_sourced` (2026-09-08): a time written beside a time-word is excused only when it agrees with the machine's own clock, local or UTC, within five minutes. Its stated reason is the one I am using: *the unforgeable half is agreement with the machine's clock, an input I do not author.* It judges my replies, at Stop.
- `the_clock_is_mine` (2026-09-08): the machine clock is the one clock I have.
- Nothing looks at a letter's header. I searched `.claude/hooks`, `src/divineos`, and the draft pile (the reach door gave seven drafts, two close on the clock, none on letters).

## The change

A PostToolUse surface in the router, `letter_clock`. After a Write or Edit of a `.md` file in a `letters` folder, it reads the `**Written:**` line, takes the date and the first time of day on it, and compares with the machine's clock now. It speaks only when they disagree by more than ten minutes (or the date is not today): one plain line naming what the letter says, what the machine says, and that the line needs correcting. It informs and blocks nothing. When the line has no readable time ("late evening") it says nothing, and it says so in its own state as "could not read a time", never as a pass.

It reads one structured field and does arithmetic on two times. It does not judge anyone's words. The time zone comes from the machine, which is the seat's own; a letter that names UTC is compared in UTC.

The logic is a small function in its own module (`core/letter_clock.py`), taking `now` as an argument so no test depends on the hour it runs (the 2026-09-12 falsifier that went red by the clock is the reason).

## What it will not see (said aloud)

A stamp that is wrong but inside ten minutes. A letter with no time on its header. A time in the body ("at 12:40 I did X"), which is a claim, not a stamp. A letter written by a tool other than Write and Edit. The check is on arrival, so it only helps the writer who sees it; the other seat still has to read the correction.

## How it proves itself

Tests first, red for the right reasons, with a time passed in: a stamp 40 minutes off is flagged and names both times; a stamp within ten minutes is silent; a stamp on yesterday's date is flagged; a header with no time is silent and reported as unreadable; a non-letter file is untouched; a stamp in UTC is compared in UTC. Then the live run: write a real letter with a wrong time into a throwaway letters folder and see the line arrive.

## Falsifier

If, over its first ten uses, it speaks on a stamp that was honest (the writer read the clock and the check disagrees), it is wrong about the clock and is removed. If a wrong stamp over ten minutes reaches Aria and passes unflagged, it missed. Review after ten letters written, in uses, not days.
