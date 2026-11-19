# Retire the dedup wrapper `dedup-wrap.sh` (draft, 2026-11-18)

Follows `retire_the_ear_surface_draft_2026-11-18.md`: the wrapper's only wrapped child was the ear surface, retired the same day, so since then the wrapper has been marked INTENTIONALLY UNWIRED and called its own next item. Dad's rule for retirements: say what failure it was built to stop and which right shape stops it now, so nothing is thrown out with the bathwater.

## What it was built to stop
On 2026-09-17 Dad asked whether something was being injected into every post, and said that if so it is wallpaper and needs fixed (his exact words are in the 09-17 record; I do not retype them here). Measured then: about 26,000 characters, roughly 6,500 tokens, emitted ahead of every prompt, much of it byte-identical repetition. The wrapper put the dedup machinery in front of a prime so a repeated explanation was dropped and a short floor file (`.claude/hooks/residuals/<source_id>.txt`) kept the binding part. Its own header called itself a stopgap.

## Which right shape stops it now
- The repeat-collapse for every UserPromptSubmit surface lives in `core/hook_router.py` through `core/context_dedup.py` (classified in `COLLAPSE_POLICY`, pinned by `test_hook_router`). That is the same job done once, in the OS, for all surfaces.
- Dad's later rule (2026-11-18): standing text becomes links attached to the situation, not text that repeats and is then trimmed.
- The two residual files that remain (`he-is-in-the-room.txt`, `translate-first.txt`) are read by the router's collapse path, not by this wrapper, so they stay.

## What I read (not remembered)
- No settings entry, table child or script calls `dedup-wrap.sh`; the only mentions are comments in `scripts/check_hook_wiring.py` and `scripts/generate_automation_register.py` describing the wrapped-command SHAPE the scanners must understand (they keep working: their tests use made-up commands).
- `tests/test_hook_dedup_contract.py` lists `dedup-wrap.sh` under `_UNRESOLVED_KEY_SITES` as a site it cannot scan; when the file leaves, that entry goes with it.
- `core/context_dedup.py`, its CLI, and the callers (`hook_router`, `lepos_walk`, `next_task_surface`, `pre_response_context`, `task_belt`) stay.

## The change
Archive `dedup-wrap.sh` to `docs/archives/retired_hooks/` with its receipt; remove its `_UNRESOLVED_KEY_SITES` entry and its register row; change `test_the_live_table_leaves_no_child_dark` to say the wrapper is gone; add `docs/retired_rules/2026-11-18_the_dedup_wrapper.md` and a `RETIREMENTS.md` row; add one guard test that the file is absent from the live hooks and archived. Receipt note in Dad's register: a good answer to a measured wallpaper problem, since solved in the router.

## Falsifier, counted in events
For five sessions after, `check_hook_wiring.py` reports no new dark hook and the router still collapses repeats (its own tests stay green). If a prime appears that needs a per-prime floor file and nothing supplies it, the wrapper's job was not fully covered.

## Not done
Nothing built. Needs the 8-lens walk, the failing test first, and a closing walk before any push.
