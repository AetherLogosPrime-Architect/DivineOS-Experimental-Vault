# Two instruments that misled me today (rough draft, 2026-11-19, nothing decided beyond the two small fixes)

Dad, 2026-11-19: *"it means your instrument needs fixed lol or you build yourself a new one and retire the old one as the default"*. Today three instruments answered me wrongly, and every time I first blamed the wrong thing. Two are small enough to fix now.

## What happened, and the correction I owe
1. `divineos forget` said "No knowledge entry matching '<id>'" for 21 ids that were live in the table. The ids I fed it carried an invisible Windows carriage return from my own listing. The message gave no hint. Stripped, 21 of 21 worked.
2. `scripts/precommit.sh` stopped before checking anything, because bare `python` on this machine is the global install, which points at Aether's checkout. The stop was honest (its first check is "which tree am I about to measure"), but the repair was left to me by hand.
3. **My wrong claim.** I told Dad the `divineos` command on my path runs Aether's checkout. I had tested bare `python`, not the command. Run from this folder, the command goes shim, wrapper, this checkout's sealed environment, my tree (checked 2026-11-19). The wrapper's own header says only `python -m divineos` and bare `python` bypass it. Withdrawn.

## The two fixes
- `_resolve_knowledge_id` (shared by ten commands) strips whitespace and carriage returns before the lookup, and a miss prints the id exactly as received in repr form so a hidden character is visible the first time.
- `scripts/precommit.sh` picks this checkout's own interpreter (`.venv`, else `.direnv/python-*`, nearest checkout first then the parent checkout for a worktree) and puts it first on PATH, and sets PYTHONPATH to this root's `src`, before its existing verify-import check. If no environment is found it leaves PATH alone and the existing stop speaks. It does not source the hook library, because sourcing it installs an exit trap and writes a false "hook" row into the shared timing log.

## Why not build a new instrument
The `divineos` command already routes correctly from a checkout. What was missing was the script choosing its own interpreter, and the input being tolerant. Both are the smallest shape that makes the failure unavailable (Dad's rule: structure, not a resolution to be careful).

## Falsifier (counted in uses)
If, in the next ten runs of the pre-commit script from my checkout, any stops for "interpreter does not load this repository", or any `forget` or sibling command answers "No knowledge entry matching" for an id that is live in the table, the fix did not hold.
