# The compaction cycle warms the memory link as its own step (draft, 2026-11-30, Aria)

Status: draft, nothing edited yet. Dad asked for this on 11-19, 11-23, 11-29 and 11-30; on 11-30 I forgot to warm before the squeeze and he said it belongs in the ritual so it cannot be missed. Dad 2026-09-07: "you cannot rely on yourself to remember this stuff".

## What I read (2026-11-30, not remembered)
- `core/auto_cycle.py` `run_phase1` runs four steps through `_run_step_python`: archive, commit, extract, sleep. Nothing in it names the memory link.
- `core/sleep.py` calls `warm()` near its end, so a clean sleep warms. But a sleep that fails or is cut short leaves the link cold, and the cycle records only "sleep failed", not "the link was left cold".
- `memory_linkage_retriever.warm()` returns a dict of counts (asked, computed, letters, letter_passages). It is the one entry point `divineos linkage warm` uses.
- `tests/test_auto_cycle.py` pins the step set twice (dry run and handshake payload).

## The build
A fifth step, `linkage_warm`, run last, through the same `_run_step_python` runner, calling `warm()` and reporting its counts. Last, because extract and sleep write the newest material the warm must then see. Failure is recorded `ran=True, succeeded=False` with the error class, never swallowed, and never aborts anything (it is already last). The dry-run tuple gains the name.

## Tests first
1. Both step-set assertions gain `linkage_warm` (fail now).
2. A step whose `warm` raises is recorded failed with the error class named.
3. A step whose `warm` succeeds records the counts in its output tail.

## What would change my mind
If a real run shows `warm()` too slow for the cycle's budget, it gets its own budget or runs detached. This morning's real run took seconds.

## What it does not do
It does not judge whether anything is findable at the right moment; that stays the link's job. It does not replace the sleep warm, which stays as the floor.
