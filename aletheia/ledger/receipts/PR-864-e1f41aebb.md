# Receipt for PR 864

**Written:** 2026-12-20 17:35 PT (machine clock)

## GitHub says
- title: audit prepare-merge refuses when the external confirm no longer covers the branch
- state: OPEN draft=True base=main
- head: `e1f41aebbb219f8132beb03f95d7544d131ee4d3`
- mergeStateStatus: BLOCKED

## Fetch
- fetched `e1f41aebbb219f8132beb03f95d7544d131ee4d3`; equals GitHub's head: **True**

- base tip `cb880213a9dc11d2408d0a892a90fcd23438f42d`

## Merge onto base (git merge-tree)
- CLEAN

## Files the PR changes (vs merge base)
- A docs/drafts/prepare_merge_binds_the_check_to_the_pr_and_refuses_when_it_cannot_check_draft_2026-11-19.md
- A docs/drafts/the_newest_confirm_and_the_exact_patch_id_draft_2026-12-20.md
- M src/divineos/cli/audit_commands.py
- M tests/test_audit_prepare_merge_tree_hash.py
- A tests/test_prepare_merge_refuses_when_the_confirm_no_longer_covers_the_branch.py
- A tests/test_the_newest_confirm_and_the_exact_patch_id.py

- removed from main (deleted, or renamed away): none

- lines removed from main, by file:
  - 9 line(s) removed: src/divineos/cli/audit_commands.py

## Tests
### at the head: pytest exit 0
```
PASSED tests/test_the_newest_confirm_and_the_exact_patch_id.py::test_the_exact_id_is_read_back_by_its_own_label_and_not_mistaken_for_the_stable_one
41 passed, 2 warnings in 55.70s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

### with the PR's code put back to main's: pytest exit 2
```
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!
2 errors in 1.86s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

- positive control passes: True; negative control failed on an assertion: False
- tests that still PASS with the PR's code removed: 0 (fine if they test old behaviour; read them)

## Full suite
- at the head: pytest exit 1; `3 failed, 18395 passed, 159 skipped, 36 xfailed, 12 warnings in 653.49s (0:10:53)`
- failed in the full parallel run at the head: 3
  - passed when re-run alone at the head (load/flaky, not this PR's doing, but name it): tests.test_push_watcher_sees_a_planted_fault::test_planted_fault_the_killed_helper_is_named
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

## Blockers the harness found
- negative control BROKE AT COLLECTION (import error), not at an assertion: it proves only that an import exists
- full suite: 2 pre-existing failure(s) on the base tip (name them in the verdict)
- full suite: 1 failure(s) only under parallel load (name them)

**NOT A VERDICT.** I sign only after every OWED line is answered.
