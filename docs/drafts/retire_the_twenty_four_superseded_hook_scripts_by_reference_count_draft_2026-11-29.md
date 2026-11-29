# Draft: retire the 24 superseded hook scripts, in groups by how many files still name them (2026-11-29)

Status: draft, nothing moved. Dad, 2026-11-29, exactly as he typed it: "so it all needs gone through, wired up. automated, plugged in or retired (if we made something better or its no longer needed) and put into the archives". Earlier, 2026-11-18: "all hooks must go.. the end game is no hooks all automation." And his week: finish the hooks.

Prior art read: `retire_the_three_dead_shell_hooks_draft_2026-11-19.md` (the method: `git mv` into `docs/archives/retired_hooks/`, drop the script from the test lists that name it, remove tests that read the live script and keep the ones that pin where the gate now lives, a receipt in `docs/retired_rules/` with a retired-rule guard, a pinning test, regenerate `docs/AUTOMATION_REGISTER.md`). The ear surface and the dedup wrapper went the same way on 2026-11-18.

## What the check says (measured this afternoon, read-only)

`scripts/check_hook_wiring.py`: 102 registered, 30 declared-unwired, 0 dark, 0 phantom, 0 retired-but-registered. The 30 are not mysteries: each carries a written reason in its own head. **24 say SUPERSEDED** (the decision now lives in `divineos.core.hook_surfaces`, dispatched by one of the doorbells; the registration left settings.json in the same change) and **6 say INTENTIONALLY UNWIRED**. For all 24 I checked that the successor exists in `hook_surfaces.py`, by name. Three names the checker mangled and I read by hand: `close_reach` and `compaction_reach` are in the Stop list at lines 2984 and 2990, and `require_briefing_surface` is at line 420. `post-push-verify-landing.sh` is superseded by another script, `verify-push-landed.sh`, which exists.

## The 24, grouped by how many other files still name the old script

- **Named by nothing (retire first, no other change):** `degraded-detector-gate.sh`, `still-owed-to-him-surface.sh`.
- **Named by 1 or 2 files (small update each):** `auto-goal-from-prompt`, `gh-pr-create-draft-gate`, `heredoc-escape-doorman`, `operator-asks-surface`, `self-demotion-prime`, `sibling-correction-surface`, `summary-room-stop` (1 each); `no-verify-cost-escalation`, `self-demotion-stop`, `time-estimate-tracker` (2 each).
- **Named by 3 to 6 files (tests and docs; read each):** `post-push-verify-landing` (3), `context-heartbeat` (4), `deletion-discipline` (4), `must-read-gate` (4), `compaction-reach-detector` (4), `close-reach-detector` (5), `detect-hedge` (5), `detect-theater` (5), `detect-correction` (6), `gh-pr-merge-gate` (6).
- **Named by 10 or more (the longest read):** `require-briefing` (10), `pre-response-context` (14). Those are named in the router and in hook-wiring checks themselves, so each mention may be a legitimate reference (a name in an exemption list) and not a reader of the script.

What the references are, from the six I opened: tests that assert a deny message names its remedy and list the old script as a source, tests that pin that the router carries the gate, error text in `pre_tool_use_gate.py` and `user_prompt_submit_gate.py`, `docs/AUTOMATION_REGISTER.md`, and docs and archives that cite the old name as history. A reference in an archive or a history doc stays; a reference that tells a reader to look in the old script is a lie once it moves.

## The change, in slices

1. **Slice 1 (the two with no references):** `git mv` into `docs/archives/retired_hooks/`, a receipt, a pinning test that the two are not in `.claude/hooks/`, regenerate the register, `divineos delete-justify` filed for each first. Run the wiring check, the hook-related tests and the precommit.
2. **Slice 2 (the one-and-two-reference group):** the same, plus update the one or two files that name each.
3. **Slices 3 and 4:** one hook at a time, each with its references read, because a test that lists the old script as a source of a remedy message should now list the successor surface.
4. **The six "intentionally unwired":** each reason read whole before deciding wire, keep or retire: `circle-first-compose-prime` and `translate-first-compose-prime` (reminders about failures that Stop checks now refuse), `history-claim-signal` (built and disarmed the same day), `instrument-read-doorman`, `post-push-audit-visibility` (git has no client-side post-push hook), `prior-art-before-new-file`. Two of them look retirable on their own words; I read all six first.

## Two seats, one build (rule 17)

My tree carries these scripts and Aria's main-based tree may not: the 11-19 draft says her tree registered three the branch had already retired. So before anything moves, Aria lists which of the 30 exist on her seat, and the build is one change that serves both, with the registration hunks differing where our trees differ.

## What must not happen

- No script moved while a test or a router path still reads its contents.
- No deletion: archive with a receipt, reversible (his words: put it in the archives).
- No claim that something is retired before the wiring check, the tests and the precommit pass on the moved tree.
- Aletheia's blanket review at the merge, as for everything on this branch; nothing pushed.

## Falsifier

After slice 1, if the wiring check reports anything dark or phantom, or any test that passed before fails, the grouping is wrong, and I stop and read what the check says before slice 2.
