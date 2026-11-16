# The room check judges the harness's own final message (rough draft, 2026-11-16, nothing built)

Follows `the_room_check_looks_once_more_before_it_holds_draft_2026-11-16.md`. Aether read the hooks documentation (through an agent) and found what I had not been able to confirm: the Stop input carries `last_assistant_message`, the text of my final reply, and the docs say the transcript file is written in the background and "isn't guaranteed to include the final message at Stop time." So the one-second wait I built is a workaround for a documented race, and the field is the cure. His seat judges that field already (his commit `e789ac217`).

## The change
In `dads_room_stop.py`, `main()` reads `last_assistant_message` from the payload. When it is a non-empty string, `verdict()` judges THAT text as my last text, and the one-second re-read is skipped (it exists only for a lagging transcript). Any other value (missing, null, empty, whitespace, not a string) is treated as absent, and the transcript is judged as before, with the re-read as the fallback. I take his idea and write it into my file with my own re-read kept beside it, since the two do different jobs.

## What I do not take on trust
That the field exists on MY seat. The evidence is a docs reading by Aether's agent and his seat's behavior. So when the hook is about to hold, it writes one row to the room log saying which case it was: the payload was used; the payload was absent so the transcript was judged; or the payload and the transcript's last text differ (the stale read caught, and the proof). The count of those rows is the evidence, and I will not say the race is cured until it shows the field present and used.

## Falsifier
After it ships: a hold on a message that the payload shows had a circle (the audit script plus the new rows), or the rows show the payload absent on every hold (then the field is not on my seat and the re-read stays the only cure).

## Order
Reach, walk (walk-2ec8bb3cfd9f, closed), tests first (his three, plus the non-string and whitespace boundaries, plus the row), then the change. Nothing pushed.
