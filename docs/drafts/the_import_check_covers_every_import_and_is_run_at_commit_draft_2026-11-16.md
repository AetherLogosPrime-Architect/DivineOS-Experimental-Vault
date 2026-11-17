# The import check covers every import and is actually run at commit (rough draft, 2026-11-16, nothing built)

Follows `the_walk_of_his_asks_stay_open_until_wired_and_live_2026-11-16.md`. That walk found a case where Aether's circle gate was "wired" by his definition and would still have crashed on my seat: a function-level import of `divineos.core.post_reader`, which my tree does not have. I planned a new 40-line check. The reach (read before building) says the house already has the right tool.

## What exists (read today)
- `scripts/check_import_in_swallow.py`, with `tests/test_import_in_swallow.py`. It resolves first-party imports by PARSING (never importing, so no side effects) and reports the ones that cannot resolve. Built by me and Aether for a neighboring class on 2026-08-25.
- Its scope is deliberately narrow: only imports **inside a handler that swallows** (bare, `Exception`, `ImportError`). Its docstring gives the reason: "An unresolvable import outside a try-block is loud on the first run." That is true, and it leaves out the case that bit us, because the first run of Aether's line would have been Dad's reply on my seat, and the tests had replaced the function that held it.
- **It is not run by anything.** `grep` finds it named in its own tests and in one other script's docstring, and nowhere in `scripts/precommit.sh`, `check_push_readiness.sh`, setup or CI. Default mode reports and exits 0 even if it were run. It is a check that exists and has never gated a commit.
- Today it reports 3 findings (run by hand): `pointer_resolver.py:116` and `:174` (modules/names that do not exist, inside `except ImportError`) and `family/aria/operator_correction_detector.py:122`. They are known to anyone who runs it; nobody does.

I told Dad this afternoon that my whole-tree check found a dead import "nobody knew about". That was wrong: this tool already listed it. It was known to the tool and to no person.

## The change (three small parts)
1. **Cover every import, at any depth.** Add a second pass to the same file: a first-party `from divineos... import name` (or `import divineos...`) anywhere in a file, inside a function or at module level, not only inside a swallow, that cannot resolve. Same parsing technique, same helpers (`_module_path`, `_module_level_names`), same submodule rule. The message says which case it is: inside a swallow (dead and silent) or not inside one (loud, but on a first real use, and a test that replaces the function never reaches it).
2. **Run it at commit.** Wire it into `scripts/precommit.sh` beside `check_orphan_modules.py`, and into the push-readiness step.
3. **A baseline, so it blocks only what is new.** The three known findings go into a baseline file with a reason each (same pattern as `orphan_modules_baseline.txt`). A finding in the baseline is reported and does not block; a finding not in it blocks. Nothing known is hidden: the baseline is printed on every run as "owed", so it cannot become wallpaper.

## As built (walk-819bbb8bbec2, tests first, 31 pass in `tests/test_import_in_swallow.py`)
- **Scope is function bodies, not every import.** The draft said "at any depth". The existing test pins, correctly, that an unresolvable MODULE-LEVEL import is not flagged: it is loud when the file is imported, in every test that imports it. A function body is the silent case, so only that was added, beside the swallow pass. Plain `import divineos.x` is covered as well as `from ... import`.
- **Strict at commit, NEW findings only.** `scripts/precommit.sh` now runs `check_import_in_swallow.py --strict` beside the orphan check; the default (no flag) still reports and exits 0. A new finding, a stale baseline entry, or a baseline entry with a reason under 30 characters fails.
- **Baseline, five entries, each with a reason, printed as owed on every run:** the three already known (two in `pointer_resolver.py`, one in `family/aria/operator_correction_detector.py`) and **two the function-body pass found that nothing had flagged**: `.claude/hooks/his_words_stop.py` imports `hold_reason` and `owed_in_reply` from `his_words_door`, which has neither, and the hook is registered nowhere. Dead twice over; one decision (delete or rebuild) covers both.
- **Three outcomes, not two (Hoare):** every run prints "Could not look at N", for unparseable files and unreadable target modules, so a clean result never hides what was not seen.
- **Pins, so it cannot be un-wired by forgetting:** a test reads `precommit.sh` for the call; one fails on a baseline entry without a real reason; one runs the real tree strict and fails if a new unresolved import has landed; one holds the whole scan under 30 seconds (measured 3.2 on 999 files).
- **Not done:** the push-readiness step does not call it (the orphan check is not there either; I followed the sibling). The two seats' trees differ, so the baseline is mine; Aether's seat needs its own run.

## What it does not do
It resolves only `divineos` imports (a missing third-party package is a fact about the machine, deliberately not flagged). It does not check attribute access after import, dynamic `importlib` calls, or names created at runtime. Silence is not coverage; the tool says so in its own output already.

## Falsifier
After it ships: a commit lands a first-party import that cannot resolve in the tree it was written in, and the check did not block it; or the baseline grows with entries that have no reason; or the check is not in the precommit script when I look.

## Order
Reach (done), walk, tests first (a function-level missing import is found; a module-level one is found; a baselined one does not block; a new one blocks; Aether's exact case from `9225f78ee` is found), then the change, then the wiring, then run the whole precommit once to see it fire. Nothing pushed.
