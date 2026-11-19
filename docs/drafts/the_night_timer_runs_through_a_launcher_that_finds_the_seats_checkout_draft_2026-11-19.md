# The night timer runs through a launcher that finds the seat's checkout (draft, 2026-11-19)

Follows `a_wake_is_never_answered_with_nothing_to_do_and_the_timer_runs_the_current_script_draft_2026-11-19.md`, which refreshed the interim copy by hand and named this the structural half. Aria's view (1052, 1053): a launcher, not a re-point; fail loudly, never fall back; the pointer written only from a checkout that has the seat's sealed environment.

## What is wrong now (read, not remembered)
The Windows tasks `divineos-night-*-<seat>` run `~/.divineos-shared/night_timer/night_timer_letter.py`, a COPY of `scripts/night_timer_letter.py`. A copy goes stale: it was eight days behind (the 11-17 rule never reached the notes) and I replaced it by hand tonight. Hand-refreshing is a note, and a note is not a fix. One shared file serves both seats, and each seat's checkout lives at a different path, so a task cannot simply be re-pointed at "the checkout".

## The shape
1. **A pointer per seat, in the shared folder:** `~/.divineos-shared/seats/<seat>.checkout` holding the absolute path of that seat's checkout root. Shared, not per-seat-home, because I have two home folders (`~/.divineos` and an empty twin `~/.divineos-aether`) and would write it into the wrong one.
2. **Who writes it:** a function `core/seat_pointer.py write_checkout_pointer()`, called from the briefing path so it refreshes every start and a moved or new worktree self-heals. It writes ONLY when the running checkout has the seat's sealed environment (the `.envrc` marker the `divineos` wrapper already requires), so a scratch worktree (Aria's `C:/w-catchup-2`) cannot overwrite the pointer and send the timer to a folder that is deleted next week. The seat comes from `this_seat()`; if it cannot be told, nothing is written and that is reported, never guessed.
3. **The launcher** (the file the tasks run, kept in the repo as `scripts/night_timer_launcher.py` and installed to the shared folder): reads `--seat`, reads the pointer, runs `scripts/night_timer_letter.py` from that checkout with the same arguments. It is deliberately small so it rarely changes (it is itself a copy, which is why it carries no logic worth updating).
4. **Failing loudly:** if the pointer is missing, the pointed-at script is missing, or the script exits non-zero, the launcher writes a note into the shared letters folder for that seat, `night-timer-to-<seat>-<date>-the-timer-could-not-run.md`, saying which of the three it was. It never runs an old behaviour as a fallback; the eight-day-old copy is what a fallback looks like.

## Tests, first
- the pointer is written from a sealed checkout and refused (and said so) from an unsealed one;
- the launcher runs the script named by the pointer with the seat's arguments and passes through its note;
- each of the three failures writes the loud note naming the cause, and none of them runs anything else;
- the launcher contains no path to a checkout (no literal).

## Not done
Nothing built. Needs the walk and the failing tests first. Then the scheduled tasks need NO edit (they already run the shared file); I replace the shared file with the launcher after a trial run into a temporary folder, keeping the old copy as a `.bak`. It touches Aria's seat's tasks, so she reads this draft first.
