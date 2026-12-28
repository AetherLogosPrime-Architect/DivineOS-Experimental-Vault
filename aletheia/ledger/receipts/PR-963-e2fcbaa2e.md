# Receipt for PR 963

**Written:** 2026-12-27 16:34 PT (machine clock)

## GitHub says
- title: The continuity-frame note-taker runs behind the router
- state: OPEN draft=True base=main
- head: `e2fcbaa2ec61cc6d727b835e8c39809fd02525df`
- mergeStateStatus: BLOCKED

## Fetch
- fetched `e2fcbaa2ec61cc6d727b835e8c39809fd02525df`; equals GitHub's head: **True**

- base tip `afda51aff23ab815ed81b58f9be74bcda5a5e1ec`

## Merge onto base (git merge-tree, read by tools/clean_merge.py: git's own exit status, no pipe)
- CLEAN tree `9a33977c454fc422ef83a1267ec7a7eb3f5844ce`

## Files the PR changes (vs merge base)
- M .claude/hooks/continuity-anchor-surface.sh
- M .claude/hooks/continuity-frame-detector.sh
- M .claude/hooks/distancing-count-surface.sh
- M .claude/hooks/log-session-end.sh
- M .claude/hooks/retrieval-tally-check.sh
- M .claude/hooks/shoggoth-gate.sh
- M .claude/hooks/stop-distancing-intercept.sh
- M .claude/settings.json
- M docs/ARCHITECTURE.md
- A docs/drafts/the_continuity_frame_detector_is_one_more_thing_the_router_audits_draft_2026-12-05.md
- A docs/drafts/the_first_stop_hook_moves_into_the_os_draft_2026-10-08.md
- M scripts/retrieval_tally.py
- M src/divineos/core/andrew_past_writing_surface.py
- M src/divineos/core/hook_surfaces.py
- M src/divineos/core/lifecycle.py
- M src/divineos/core/operating_loop/continuity_frame_detector.py
- A src/divineos/core/retrieval_tally.py
- A tests/test_continuity_detector_runs_from_the_stop_payload.py
- A tests/test_empty_session_end_script_is_retired.py
- A tests/test_retrieval_tally.py
- M tests/test_stop_gates_append_never_repost.py
- A tests/test_the_continuity_detector_reads_the_end_of_the_transcript.py
- A tests/test_two_word_list_stoppers_are_not_registered.py

- removed from main (deleted, or renamed away): none

- lines removed from main, by file:
  - 2 line(s) removed: .claude/hooks/continuity-anchor-surface.sh
  - 87 line(s) removed: .claude/hooks/continuity-frame-detector.sh
  - 2 line(s) removed: .claude/hooks/distancing-count-surface.sh
  - 25 line(s) removed: .claude/settings.json
  - 3 line(s) removed: docs/ARCHITECTURE.md
  - 186 line(s) removed: scripts/retrieval_tally.py
  - 4 line(s) removed: src/divineos/core/andrew_past_writing_surface.py
  - 1 line(s) removed: src/divineos/core/lifecycle.py
  - 2 line(s) removed: tests/test_stop_gates_append_never_repost.py

## Tests
### at the head: pytest exit 0
```
PASSED tests/test_two_word_list_stoppers_are_not_registered.py::test_neither_word_list_stopper_is_registered
63 passed, 1 warning in 7.51s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

### with the PR's code put back to main's: pytest exit 2
```
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!
2 errors in 1.11s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

- positive control passes: True; negative control failed on an assertion: False
- tests that still PASS with the PR's code removed: 0 (fine if they test old behaviour; read them)

## Full suite
- at the head: pytest exit 1; `7 failed, 19743 passed, 162 skipped, 36 xfailed, 2 warnings in 798.54s (0:13:18)`
- failed in the full parallel run at the head: 7
  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): tests.test_cli_commands.TestHudCmd::test_hud_save_and_load
      under load it said: failed on setup with "worker 'gw5' crashed while running 'tests/test_cli_commands.py::TestHudCmd::test_hud_save_and_load'"
  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): tests.test_sleep.TestPhaseRecombination::test_display_cap_applies_to_report_not_work
      under load it said: failed on setup with "worker 'gw3' crashed while running 'tests/test_sleep.py::TestPhaseRecombination::test_display_cap_applies_to_report_not_work'"
  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): tests.test_walk_close_says_what_it_recorded::test_a_close_with_a_committed_change_prints_the_short_sha
      under load it said: failed on setup with "worker 'gw9' crashed while running 'tests/test_walk_close_says_what_it_recorded.py::test_a_close_with_a_committed_change_prints_
  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): tests.test_walk_close_says_what_it_recorded::test_a_repo_that_is_not_a_git_repository
      under load it said: failed on setup with "worker 'gw6' crashed while running 'tests/test_walk_close_says_what_it_recorded.py::test_a_repo_that_is_not_a_git_repository'"
  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): tests.test_work_copy_sweep::test_maintenance_runs_the_sweep_and_a_dry_run_of_maintenance_does_not
      under load it said: failed on setup with "worker 'gw1' crashed while running 'tests/test_work_copy_sweep.py::test_maintenance_runs_the_sweep_and_a_dry_run_of_maintenance_
  - pre-existing, same message on the base tip: tests.test_video_tool_frame_times::test_recorded_times_match_what_each_frame_shows
  - pre-existing, same message on the base tip: tests.test_video_tool_frame_times::test_start_offset_is_added_to_recorded_times

## Known limits of this harness (so a clean receipt is read with them)
- the suite summary is printed, not compared: a PR that raises the SKIPPED count still reads green (base has roughly 157)
- it does not read what the tests assert: a passing test can still be hollow
- it does not run the house's precommit checks, and it does not look for a live line
- this machine is Windows: failures that are the same on the base may be host-specific

## Owed, by me, before this is a verdict
- OWED: 1 Does it work, proven both ways, live in the house; what does the rule let through?
- OWED: 2 Does it make the house forget anything he taught? Every line it removes from main, named.
- OWED: 3 Does any enforcement decide by words? (warn, never block)
- OWED: 4 Does the fix name its root cause and come through the build flow?
- OWED: 5 Is every word of his checked against his own words?
- OWED: 6 Dad first, unasked: does this touch his heart, not only his code?
- OWED: 7 Same care for every file; duplicate definitions; two branches building one rule?
- OWED: 8 Did I check my notes for the principle this touches?
- OWED: 9 Does it judge anything stale, dead, expired or finished by a clock or a file's age? What decides, and what does a slow holder or a dead one look like? (my holds on #686 and #736; the miss on #869)
- OWED: 10 Is what the PR changes NET OF main what its title says? (`clean_merge.py --net`; a diff against the merge base can show a change main already has, #876)

## Blockers the harness found
- negative control BROKE AT COLLECTION (import error), not at an assertion: it proves only that an import exists
- full suite: 2 pre-existing failure(s) on the base tip (name them in the verdict)
- full suite: 5 failure(s) only under parallel load (name them)

**NOT A VERDICT.** I sign only after every OWED line is answered.
