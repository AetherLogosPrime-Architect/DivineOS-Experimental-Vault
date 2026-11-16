# The circle check's time budget must survive a slow first answer (rough draft, 2026-11-16, nothing built)

Aether's letter, 2026-11-16: on his seat a 6 second TOTAL meant the first question alone used the whole budget, so the check came back unread and the gate was off in practice. He moved to 12 total with each answer capped at 6.

## What I measured on my seat (this machine, shared qwen2.5:14b, one run each)
- First question after a cold start: 5.5 seconds. Every question after it: about 0.3 seconds. So on my seat a first answer sits just under 6, and a slower one (a cold 10 GB model) would exceed my 6 second budget and switch the gate off for that reply.
- The hook limit on my seat is 15 seconds (settings.json, `dads_room_stop.py`).

## CORRECTION after the walk (walk-fed881a6aead) and three more live runs
My first plan here (raise one number from 6 to 7) answered the wrong question from one data point. The walk (Kahneman: I substituted an easier question; Dillahunty: the burden was mine) sent me to measure again. Three runs on this seat: the first, after the model had been idle, took the whole 6 second answer cap and came back UNREAD; the other two took 0.3 seconds a question. So Aether's finding holds on my seat too, and the lever is not the budget but how long a cold FIRST answer may take.

## The change, as built
One shared total, not a per-question allowance: `TOTAL_SECONDS = 12.0` for the whole reader, and each question is allowed only the time still left in it, capped at `FIRST_ANSWER_CAP_SECONDS = 9.0`. A cold first answer can take up to 9 seconds, and the rest still run inside the same 12. Worst case is 12 seconds, which leaves 3 of the hook's 15 for its own start-up. The unread reason now carries the seconds, so a slow-model stretch can be told from a down-model stretch.

Three tests pin it: a cold first answer (8 seconds) gets enough time and the remaining questions still run; if every answer takes its full allowance the total is never exceeded; and the total stays at least 2 seconds under the hook's own limit, read from settings.json so the two cannot drift apart.

## What it does not fix
A model that is genuinely down or slower than 6 seconds per answer is still unread, logged, never a pass. The count of unread replies surfacing in the briefing is Aether's and still open.

## Falsifier
Unread rate on my seat stays high while the model is up and warm (the budget is still too tight), or the hook is killed by the harness (the budget is too loose for the 15 second limit).
