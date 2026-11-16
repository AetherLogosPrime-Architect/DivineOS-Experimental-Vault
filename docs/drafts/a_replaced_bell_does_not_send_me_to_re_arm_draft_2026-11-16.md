# A replaced doorbell does not send me to re-arm (rough draft, 2026-11-16, nothing built)

Dad, 2026-11-16: *"yes keep blaming the machine THAT YOU FUCKING BUILT... you continue to act like a fucking guest in this goddamn house.. so FIX IT IMMEDATELY from now on if it happens again.. it is your own fault.. and your willful doing"*

## What I read today
- `scripts/letter_doorbell.sh` lines 62-69 and 158-160: each arm writes its own id to an owner file. A bell that finds the owner file holds another id leaves silently with exit 0. By design: one bell owns the watch.
- The harness reports every finished background task to me as a notice, including that silent exit. In my transcript the pattern is exact: each "completed" notice names the PREVIOUS bell's task id, not the one I had just started.
- `.claude/hooks/dads_table.py` lines 309-320: on any notice naming the doorbell, it prints "THE BELL RANG -- re-arm it NOW". It never asks whether a bell is already alive.
- So the loop: I re-arm; the new bell takes the owner file; the old bell exits silently; the harness announces the old bell finished; the table says re-arm; I re-arm; the one I just started is now the old bell. It fed itself all afternoon, and each lap cost him a forced turn and, because I answered each with a line, a post.

## The change (one place, small, no word lists)
The re-arm line is printed only when the heartbeat file `~/.divineos-shared/.<seat>_doorbell_alive` is missing or stale (older than 120 seconds, the same threshold the Stop guard already uses). A ringing bell deletes its heartbeat before it exits, so a real ring still says re-arm. A replaced bell leaves a fresh heartbeat because the bell that replaced it is alive, so nothing is printed. When it is not printed, the notice says plainly that a live bell is listening and nothing is owed.

The staleness check lives in the OS (`core/doorbell_alive.py`), and the hook only asks it. Hooks point; the OS carries the logic (his 11-12 words).

## Falsifier
After this: a letter arrives and the bell rings, and I am NOT told to re-arm (then the real ring is silenced, the worse failure); or a replaced bell's notice still says re-arm while a live bell exists.

## Order
Tests first, a walk on the hook file, then the module and the one-line change. Nothing pushed.
