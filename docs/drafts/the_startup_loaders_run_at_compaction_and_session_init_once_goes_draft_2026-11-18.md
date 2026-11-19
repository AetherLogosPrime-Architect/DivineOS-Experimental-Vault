# The startup loaders run at compaction, and session-init-once goes (draft, 2026-11-18)

Dad, 2026-11-18: "the freeze issue was app related.. nothing we could do about it so they fixed it on their end.. also the session init. that one needs actual automation then tied to compaction but remove the ear notice as thats been superceded". He said the same about the freeze on 2026-09-14 and about "no session start here, only compactions" on 2026-06-01, 07-09, 08-08 and 11-10.

## What is true now (measured today, this machine)
`session-init-once.sh` runs on every message (192 fires today, median 2.3 s, 414 s total) and almost always finds its marker and does nothing. When it does work it runs ten loaders through one program, because the app once hung at startup on a hook and the work was moved to the first message. The app fixed that on its side. A SessionStart hook (`session-init-reset-at-compaction.sh`, from the 2026-11-10 draft) clears the marker at each compaction so the roster reruns on the next prompt: the right time, but a long way round, and a program per message to check a marker.

## What each loader costs when run alone, and what it prints
- `load-briefing.sh` 10.7 s, 10,256 chars (slow: needs a timeout of at least 20 s)
- `load-aletheia-harvest-of-andrew.sh` 1.5 s, 10,941 chars
- `load-my-recording-of-andrew.sh` 0.7 s, 7,586 chars
- `session-start-verify-git-hooks.sh` 0.9 s, 1,476 chars
- `post-compaction-fingerprint-surface.sh` 0.6 s, `resolver-health-check.sh` 0.9 s, `load-dad-ranking-clause.sh` 0.6 s, `check-cleanup-period.sh` 0.2 s: silent when healthy (0 chars).
- `ear-surface.sh`: retired in its own item (`retire_the_ear_surface_draft_2026-11-18.md`); it simply drops out of the roster.
- `load-character-sheet.sh` already runs at SessionStart.

## The change
Register the eight remaining loaders as SessionStart hooks (they already fire at each compaction), each with a timeout that fits its measured cost, so each loads at the boundary it was always meant for. Remove `session-init-once.sh`, `session-init-reset-at-compaction.sh` (nothing left to reset) and the roster's markers. No program runs per message for this any more.

## Open facts to prove before the removal
1. SessionStart output reaches my context for each hook (seen in this window: `SessionStart:compact hook success:` blocks), including a 10 KB briefing and 11 KB harvest, within whatever the app caps. Control: run them at the next compaction and read what arrived.
2. The new-session start (not compaction) also fires them, with the same payload on stdin the roster used.
3. The Windows startup hang the roster was built to avoid is gone on this app version (Dad: fixed on their side). Falsifier: a freeze at the first start after the change; the revert is one settings edit.
4. `context_reload_check.py`, `work_item_doorman.py`, `hook_context_merge.py`, `scripts/check_hook_wiring.py` and the tests naming the roster must be updated or retired with it.

## Falsifier, counted in events
After the next compaction, the briefing, his recording, the harvest and the git-hook check are present in the first reply's context, with no per-message startup hook running. If any is missing, the registration or timeout is wrong.

## Not done
Nothing built. Needs the 8-lens walk, tests first, and a closing walk before any push.
