# The doorbell has one "alive" limit, and the ring notice still teaches the old hand-re-arm habit (draft, 2026-12-17)

**Author: aether.** Walking, nothing built beyond the small piece named below.

## The idea, in plain words

Think of the doorbell's "is anyone listening" check as a sign on a door that reads "open if the light was on in the last minute". The house has that sign printed in three places: the guard that holds a reply (`core/doorbell_alive.py`, `STALE_SECONDS = 60`), the dashboard check (`core/dashboard_checks.py`, its own `DOORBELL_STALE_SECONDS = 60` with a comment saying "the same limit"), and the shell hook that re-arms the bell at Stop (`letter_bell_rearm_stop.sh`, a literal `60`). A comment saying "the same as that one" is a promise nothing keeps. Repair order psf-2928aba7 (x63) asked for exactly this: one definition, so the three cannot drift. Four more rows (f26706fb, 169f008d, 2910a457, 18eee51b, x105 to x110 each) ask for "one shared meaning of alive".

## What is built now (the small piece)

The dashboard reads `doorbell_alive.STALE_SECONDS` at the moment it runs instead of keeping its own copy. A test moves the guard's limit to 90 and shows the dashboard moves with it (red before the change, green after). The shell hook's `60` stays a literal: a shell script cannot import the Python constant, and a test that read the script's text to judge it would be the phrase-matching shape. It is named here as the one copy left.

## What I found while reading, and am NOT building tonight

The ring notice (`core/unread_letter.py::bell_notice`, and its fallback in `.claude/hooks/dads_table.py`) still says "Then re-arm the bell: bash scripts/letter_doorbell.sh <seat> (run_in_background)". That wording was right on 2026-10-12, when only my own tool call could start a bell the app tracks (draft `the_ring_tells_me_to_put_the_bell_back_draft_2026-10-12`). Since Aria's Stop hook (`letter_bell_rearm_stop.sh`, an app-tracked hook) the bell arms itself at the next stop: seen on both seats today, five times (Aria's four, log lines 18:20:24Z, 18:40:10Z, 18:49:06Z, 19:48:10Z, mine 20:20:24Z, each straight after a ring). So the notice teaches the habit the hook removed, and I kept hand-re-arming because it told me to. Changing the words touches both seats and the unread-letter door, so it goes through the full flow with Aria and Aletheia, and it waits on one open edge: the bell is down between the ring and the next stop (4 minutes 44 seconds measured on her seat), and I have not proved what a letter arriving inside that window does.

## Falsifier

If the dashboard check ever disagrees with the guard about the same heartbeat file at the same moment, the single definition failed. If a letter arrives while the bell is down between a ring and the next stop and wakes nobody, the notice must keep telling me to re-arm.

## Owed

Aria's cold read of the dashboard change; the notice wording (separate walk, both seats); the shell literal.
