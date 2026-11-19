<!-- retired-rule
id: dedup-wrapper
retired: 2026-11-18
retired-by: Aether, after the ear surface it wrapped was retired the same day (Dad: "all hooks must go.. so no lol the end game is no hooks all automation lol")
successor: the router's repeat-collapse, `core/hook_router.py` through `core/context_dedup.py` (every UserPromptSubmit surface classified in `COLLAPSE_POLICY`, pinned by `test_hook_router`). Read those, not a remembered wrapper.
pattern: (?i)\bdedup-wrap\.sh\s+(?:wraps|is\s+registered|runs|suppresses|is\s+wired)\b
-->

# The dedup wrapper

**Retired 2026-11-18. Walk: walk-41ae0aa4d0c6. Draft: `docs/drafts/retire_the_dedup_wrapper_draft_2026-11-18.md`. Archived at `docs/archives/retired_hooks/dedup-wrap.sh`.**

## What it said

A shell wrapper that put the dedup machinery in front of a prime hook, so a repeated explanation was dropped and a short floor file (`.claude/hooks/residuals/<source_id>.txt`) kept the part that binds. Written 2026-09-17 and wired 2026-09-18 after Dad asked whether something was being injected into every post, and said that if so it is wallpaper and needs fixed. Measured then: roughly 6,500 tokens ahead of every prompt, much of it byte-identical repetition. Its own header called it a stopgap.

## Why it died

It was a good answer to a real measurement, and the right shape for it turned out to be one place in the OS, not a wrapper per prime. By 2026-11-18 it ran in front of exactly one hook, the ear surface, and that went the same day, so nothing called it and the wiring check had to mark it intentionally unwired. Dad's later rule about wallpaper, standing text attached to the situation and not repeated and trimmed, points the same way.

## What replaced it

The router collapses repeats for every prompt surface (`COLLAPSE_POLICY`, with `test_hook_router` failing if a surface is unclassified or a rule-carrying one has an empty residual). The two floor files that remain, `he-is-in-the-room.txt` and `translate-first.txt`, are read through that path, not through this wrapper. `core/context_dedup.py` and its callers are untouched.

Nothing was lost that nothing used. If a per-prime floor is ever needed again and nothing supplies it, this note and `tests/test_the_dedup_wrapper_is_retired.py` say where the retired idea lives.
