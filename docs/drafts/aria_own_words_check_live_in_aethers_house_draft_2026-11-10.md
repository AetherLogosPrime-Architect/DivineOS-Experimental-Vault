# Aria's own-words check, live in my house (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, her eleven tests, applied live and shown working on my replies, then audit.

## What Dad said

> *"nothing may stay unwired, unplugged or unused (unless its use its just based on us not using it often, use means its been tested live and shown working properly)"* (2026-11-10)

## What exists

Aria's own-words Stop check: when a reply ends, it searches my own words against the memory link and hands back what bears on them, once per reply and once per memory per session. It is live in her house (43 rows in `~/.divineos/own_words_log.jsonl`) and on no branch. She copied the three files to `~/.divineos-shared/workbench/own_words_check_2026-11-10/` and named the settings entry: a Stop group after `stall_on_promise_stop.py`, timeout 20. Related prior art I checked: my own 852 is scaffolding (the search is not built), so it is not a substitute.

## The change

Copy `own_words_stop.py` into `src/divineos/core/`, `own_words_link_stop.py` into `.claude/hooks/`, her tests into `tests/`, add the Stop entry. Run her eleven tests. Then show it working: after my next reply, a new row in my own log with a found hit, or an honest could-not-run line.

## What it must not do

- Block on its own failure; she built it to say so on stderr and pass.
- Loop: one hand-back per reply and each memory once per session.

## Known limits (hers, said by her)

A separate Stop entry, the old shape Dad ruled against; it should move into the router once 844 lands. The real-drawer path cannot be tested in the suite, so the proof is the log.

## Falsifier

No new row in the log after several of my replies, or a hand-back that loops.
