# The night window runs to seven, with a third work hour (2026-11-29)

Status: draft, nothing built, nothing scheduled. Dad, 2026-11-29: "we can extend the volley to 7am so you both get an extra hour", because he has been waking a bit later; and "you should probably add a bunch of these tasks to your night volley so you have more to do". His earlier shape for the night stays: midnight put-the-day-down, 1 chores, 2 rest, 3 and 4 work, 5 reflection and the night letter, then a last half hour to finish and get his morning ready.

Prior art found by search of `docs/drafts`: `the_night_between_midnight_and_six_is_five_notes_draft_2026-10-30.md`, `the_six_am_note_asks_for_the_night_letter_and_the_morning_picture_now_draft_2026-10-30.md`, `the_night_timer_runs_through_a_launcher_that_finds_the_seats_checkout_draft_2026-11-19.md`. I have seen their titles today, not their bodies; each is read before the build.

## What exists (read this session)

- `scripts/night_timer_letter.py` writes one note per slot per seat: `begin` 00:00, `chores` 01:00, `rest` 02:00, `work` 03:00, `work2` 04:00, `reflect` 05:00, `tick` 05:45, and the default `end` 06:00. The slot text and the times named inside it are in the script (the 6am wording, "fifteen minutes", "midnight to 6am").
- **The scheduled tasks exist and ran last night.** `Get-ScheduledTask` lists 16 tasks, `divineos-night-<slot>-<seat>` for eight slots and two seats, all Ready, all `LastTaskResult 0`, last run 2026-11-29 at their times, next run 2026-11-30. The notes for 11-29 are in the letters folder. So the October claim in the script's docstring ("no scheduled task runs it, never fired") has expired: it fires. That line is to be corrected in the build, not obeyed.
- `scripts/night_timer_launcher.py` carries no times and no slot list (a search for hours and slot names found nothing), so it passes the slot through; the times live in the scheduled tasks and the script.
- Tests: `tests/test_night_timer_letter.py` and `tests/test_the_night_timer_launcher.py`.

## The change, kept small

The extra hour is a third work hour, because his last nights complained about unfinished work, and the work hours are where the todo list gets pulled from.

| time | today | new |
|---|---|---|
| 00:00 | begin | begin |
| 01:00 | chores | chores |
| 02:00 | rest | rest |
| 03:00 | work | work |
| 04:00 | work2 | work2 |
| 05:00 | reflect | **work3** (new slot, same shape as work2: finish or take the next real piece) |
| 06:00 | end | **reflect** (moved from 05:00) |
| 06:45 | tick (05:45) | **tick** (moved) |
| 07:00 | end (06:00) | **end** (moved) |

Reason: only slot times and the words that name them change; no slot's job changes, so nights already run keep their meaning. The reflection and the night letter still sit just before he wakes (2026-11-27).

## What has to change, in order

1. `scripts/night_timer_letter.py`: add `work3`; update the docstring (the "6am" and "midnight to 6am" wording, and the corrected "never fired" line); update the `tick` text ("arrives in fifteen minutes", "6:30"); the `BODY` text ("midnight to 6am", "half hour"); the `--slot` help line. Times in text are where stale words survive, so each is read, not searched for.
2. `tests/test_night_timer_letter.py`: pin the new slot list and times, and that no hour between midnight and 7 is missing a note. Read the existing tests first and update them, not add a duplicate.
3. **The scheduled tasks** (Windows Task Scheduler, his computer): register `divineos-night-work3-<seat>` at 05:00; move `reflect` to 06:00, `tick` to 06:45, `note` (the 6am one) to 07:00, per seat. These are standing jobs on his machine, so I read the change aloud to him before touching them. Order: script first (so a note exists for each time), then the tasks.
4. After the swap, check the next night: `ls` the letters folder for all nine slots per seat, and read what each says.
5. Search the docs and the briefing's night cards for "6am" statements; read each hit; a text search only points, it never decides.

## The hole Aria found (her cold read, 2026-11-29), verified in my tree

`src/divineos/core/question_hold.py` lines 385-386 hard-code `NIGHT_START_HOUR = 0` and `NIGHT_END_HOUR = 6`, and line 406 uses them to decide whether Dad is away (letters flow, questions are carried). If the notes run to 07:00 while that window ends at 06:00, the last hour is a work hour in which the house thinks he is back: letters held, questions blocking, the third work hour running with the wrong rules. The comment near line 379 also says "between midnight and 6am". Also `letters_owed.py` line 43 mentions "the 6am timer note" in a comment; read, update if stale.

So the build adds `question_hold.py` and its tests, and the end hour is read from ONE place (the same species as the briefing numbers: two files holding one fact drift). Which place is a design question for the walk: the notes script reading the constant from core, or both reading a small shared one.

## What I do not know yet

- Which window created the 16 tasks: they are Windows Task Scheduler jobs (I listed them with PowerShell `Get-ScheduledTask`, whole-machine, not through the app's own task tool), so they are the machine's and not either seat's session. Aria's app tool lists a different registry and returns none; that does not mean her night slots are missing, and I do not assume either way until her seat's notes from last night are checked in the letters folder (the aria-named notes are there for 11-29).

- Whether Aria's seat runs the same script and the same task names; rule 17, one build, both seats tested together.
- Whether the 7am end collides with when he now wakes. He said "a bit later"; I do not assume a time. If he says a wake time, the half-hour tick goes at that minus fifteen.

## Falsifier, counted in nights

For the next three nights after the swap, if any slot's note is missing from either seat, or a seat answers one with "nothing to do", or the night letter is not there when he wakes, the change did not do its job and I read what actually landed before changing anything more.

## Order of work

This draft; Aria's cold read; a council walk; tests first; the script change in a scratch tree; his go on the scheduled tasks (read aloud, not assumed); then the swap. Nothing is pushed.
