<!-- retired-rule
id: three-dead-shell-hooks
retired: 2026-11-19
retired-by: Aether, after the pre-commit wiring check kept refusing them (Dad 2026-11-18: "all hooks must go.. the end game is no hooks all automation")
successor: the Stop router, `core/hook_surfaces.py` (the `distancing_intercept` and `response_scope_intercept` surfaces, pinned by `tests/test_the_distancing_and_scope_gates_speak_through_the_router.py` and `tests/test_response_scope_intercept_wiring.py`); `log-session-end.sh` has no successor because it did no job. Read those, not a remembered script.
pattern: (?i)\b(?:log-session-end|stop-distancing-intercept|stop-response-scope-intercept)\.sh\s+(?:is\s+registered|runs|fires|is\s+wired|blocks)\b
-->

# Three dead shell hooks

**Retired 2026-11-19. Walk: walk-0a13187b46a2. Draft: `docs/drafts/retire_the_three_dead_shell_hooks_draft_2026-11-19.md`. Archived at `docs/archives/retired_hooks/`.**

## What they said

`log-session-end.sh` was a Stop hook that used to run an extraction at the end of every turn; it was changed to a bare `exit 0` and then left behind (Aletheia F11; commit `c5ecc3cc7` took it off the Stop list). `stop-distancing-intercept.sh` and `stop-response-scope-intercept.sh` were thin shell doormen for the distancing and response-scope gates, written 2026-07-16 to close a dark-node finding.

## Why they died

Not because anything was wrong with the gates. On 2026-11-17 commit `f3850b7e3` folded both gates into the Stop router through one adapter (Stop hooks 22 to 20), so one reply is held once, in the gate's own words, and the settings entries had to stay gone or the gate would fire twice. The shell scripts were left behind in `.claude/hooks`, unregistered, and the pre-commit wiring check rightly called them dark. Neither commit is on origin/main, which is why a tree built on main still registers all three (Aria's did: 3 mentions on origin/main and in her tree, 0 on this branch). When that tree takes this branch these three entries go with it.

The rule this leaves behind, from the walk: a fold and the archiving of the old script happen in one piece, so the next fold does not leave a dead copy for a commit check to find.

## What replaced them

The router surfaces `distancing_intercept` and `response_scope_intercept`, each pinned by a test that installs the router and asserts the gate is registered on Stop and holds a real phrase once. `log-session-end.sh` had no job to replace.

Nothing was lost that anything used. The scripts are readable under `docs/archives/retired_hooks/`; this note and `tests/test_the_three_dead_shell_hooks_are_retired.py` say where the idea went.
