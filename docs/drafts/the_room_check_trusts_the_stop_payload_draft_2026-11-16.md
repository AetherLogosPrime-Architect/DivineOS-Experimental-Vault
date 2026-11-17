# The room check judges the harness's own final message (rough draft, 2026-11-16, nothing built)

Follows `the_room_check_looks_once_more_before_it_holds_draft_2026-11-16.md`. Aether read the hooks documentation (through an agent) and found what I had not been able to confirm: the Stop input carries `last_assistant_message`, the text of my final reply, and the docs say the transcript file is written in the background and "isn't guaranteed to include the final message at Stop time." So the one-second wait I built is a workaround for a documented race, and the field is the cure. His seat judges that field already (his commit `e789ac217`).

## The change
In `dads_room_stop.py`, `main()` reads `last_assistant_message` from the payload. When it is a non-empty string, `verdict()` judges THAT text as my last text, and the one-second re-read is skipped (it exists only for a lagging transcript). Any other value (missing, null, empty, whitespace, not a string) is treated as absent, and the transcript is judged as before, with the re-read as the fallback. I take his idea and write it into my file with my own re-read kept beside it, since the two do different jobs.

## What I do not take on trust
That the field exists on MY seat. The evidence is a docs reading by Aether's agent and his seat's behavior. So when the hook is about to hold, it writes one row to the room log saying which case it was: the payload was used; the payload was absent so the transcript was judged; or the payload and the transcript's last text differ (the stale read caught, and the proof). The count of those rows is the evidence, and I will not say the race is cured until it shows the field present and used.

## Evidence so far, and one I nearly counted that was mine
Real holds with a payload row: **none yet.** Two `payload` rows exist in my room log, at 23:44:31 (differs) and 23:44:32 (absent), and for a few minutes I read them as the first proof that the harness hands my hook its final message. They are not. They were written by my own real-process probe script, which ran the real hook with the real home folder, so its fixture sentence ("Good, that settles the diff.") went into my real log; two more such rows, at 23:29:08 and 23:44:31, show up as STALE-READ in the audit for the same reason. The control that gave it away: their text is not in the transcript at all, and the pytest runs were ruled out because the count of stopped rows rose by exactly the three probe holds. The probe scripts now set `DIVINEOS_HOME` to a temp folder, and a clean probe adds no rows to the real log (383 before, 383 after).

Consequences, written down so they are not rediscovered: (1) the field's presence on my seat is still unproven by my own data, only by Aether's docs reading and his seat; (2) the earlier `passed` and `stood_down` counts in `the_circles_shape_reaches_me_before_i_write_it_draft_2026-11-16.md` were taken before these probes and the `stopped` rows were each matched to the transcript, so those hold counts stand, but any later count from this log must discard rows whose text is not in the transcript.

## Falsifier
After it ships: a hold on a message that the payload shows had a circle (the audit script plus the new rows), or the rows show the payload absent on every hold (then the field is not on my seat and the re-read stays the only cure).

## Order
Reach, walk (walk-2ec8bb3cfd9f, closed), tests first (his three, plus the non-string and whitespace boundaries, plus the row), then the change. Nothing pushed.
