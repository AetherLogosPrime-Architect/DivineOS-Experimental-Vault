# The net retires itself when its bar is met (rough draft, 2026-11-16, nothing built)

Second slice of `the_line_of_stop_hooks_gets_a_role_each_or_goes_draft_2026-11-16.md`. The last slice wrote the bar on paper and marked it NOT ENFORCED (Breaker, header rot). This slice makes something run it.

## CORRECTION, same day, before it shipped: events, never days
This draft and its tests first said "seven complete UTC days". Dad's rule of 2026-10-21 (correction #393: *"no, never use time or days as a trial method, we use events or uses"*) says otherwise, and the correction store showed it to me while I was committing. Same shape as #393 itself: reaching for a calendar window. The bar is now **BAR_STARTS = 100 automatic START lines for a seat since that seat's last fallback line, in log order**. No clock, no time zones, no date arithmetic; a test pins the module to import no clock. On the real log today: aria 50 starts since her last fallback (not yet), aether 204 with none. Everything below that says days or dates is the first version and is superseded by this paragraph; the prereg (prereg-c89302ef0559) was written with the day count and its review is by SLEEP_CYCLE uses, which stands.

## The idea
`letter_doorbell_alive_stop.py` (hook 4) holds a reply while no bell is listening, as a net under the automatic re-arm (hook 1). Its role line says it stops holding after seven days with zero fallbacks. So the hook asks the OS one question before it blocks: "may I still hold?" The OS reads `~/.divineos-shared/bell_rearm_log.txt` and answers. When the answer is no, the hook does not block; it records "demoted: would have held" and lets the reply go. Hooks point, the OS carries the logic (his 11-12 words).

## The rule (a function of the log and the clock, nothing else)
For one seat, the net may stop holding only when ALL are true:
- each of the 7 complete UTC days before today has at least one line for that seat from the re-arm hook (a pass, a start, a ring, a quiet end), so a seat or a day with no activity proves nothing (Knuth);
- no `fallback` line for that seat on any of those 7 days or on today.
Anything else, including an unreadable or missing log, a malformed line, or fewer than 7 days of history, means: keep holding. It fails toward holding, never toward silence.

A fallback after demotion is still written (the grace path already writes it). That line resets the bar by itself, so the net comes back without anyone remembering to put it back.

## Why this shape
- It makes the bar run, which was the one thing the walk said the paper bar lacked.
- It turns a blocking hook into a count without deleting it, reversible by deleting nothing: the hook still exists and still logs.
- No keyword reads anyone's words; it reads timestamps and one fixed word the hook itself writes.

## Falsifier
After demotion, a letter is missed and no fallback line appears for the missed stretch (the net should have held and recorded). Or: the bar is met on a seat that had a day with no activity (the minimum-activity rule is broken).

## Dates, said so it is not discovered later
On today's log (aria: fallbacks all on 2026-11-14, none since) the bar is first met on 2026-11-22, because 11-15 through 11-21 would be the seven clean days and 11-14 is the last fallback. Nothing demotes before then, which is correct.

## Order
Reach, walk, then tests first, a pre-registration for the new module (a new mechanism with a threshold), then the module and the one-line call in the hook. Nothing pushed.
