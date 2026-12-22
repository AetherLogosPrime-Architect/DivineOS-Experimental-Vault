# Receipt for PR 907

**Written:** 2026-12-21 19:58 PT (machine clock)

## GitHub says
- title: His asks stay open until live: sort opens the row, work binds to it, the doorman names it, standing needs a home
- state: OPEN draft=True base=main
- head: `f61ecbbb820aeeb95282f8c72aeb4777d06dbeea`
- mergeStateStatus: BLOCKED

## Fetch
- fetched `f61ecbbb820aeeb95282f8c72aeb4777d06dbeea`; equals GitHub's head: **True**

- base tip `3cb7e7a112137207f56a900ff9f0d0eddf34c376`

## Merge onto base (git merge-tree, read by tools/clean_merge.py: git's own exit status, no pipe)
- CLEAN tree `6c1fb33ad8fbd9be3fd077fd9090b2ea3c21ced9`

## Files the PR changes (vs merge base)
- M CLAUDE.md
- M README.md
- M docs/ARCHITECTURE.md
- A docs/drafts/a_machine_notice_is_never_filed_as_his_goal_draft_2026-12-09.md
- A docs/drafts/a_standing_sort_names_where_it_was_built_in_draft_2026-12-09.md
- A docs/drafts/the_doorman_names_his_open_asks_draft_2026-12-09.md
- A docs/drafts/the_night_asks_what_of_his_is_still_not_done_draft_2026-12-09.md
- M src/divineos/cli/his_commands.py
- M src/divineos/cli/work_item_commands.py
- M src/divineos/core/auto_goal.py
- M src/divineos/core/his_asks.py
- M src/divineos/core/station_marks.py
- M src/divineos/core/work_item_doorman.py
- A tests/test_a_build_sort_opens_the_request_row_by_itself.py
- A tests/test_a_standing_sort_names_where_it_was_built_in.py
- M tests/test_auto_goal.py
- M tests/test_his_asks.py
- M tests/test_his_voice_ends_the_turn.py
- M tests/test_proceed_is_not_noise.py
- M tests/test_sort_first.py
- A tests/test_the_doorman_names_his_open_asks_beside_the_bind_command.py
- A tests/test_the_night_names_how_to_see_his_open_asks.py
- A tests/test_work_can_be_tied_to_his_ask_from_the_command_line.py

- removed from main (deleted, or renamed away): none

- lines removed from main, by file:
  - 1 line(s) removed: CLAUDE.md
  - 4 line(s) removed: README.md
  - 1 line(s) removed: docs/ARCHITECTURE.md
  - 3 line(s) removed: src/divineos/core/auto_goal.py
  - 1 line(s) removed: src/divineos/core/his_asks.py
  - 1 line(s) removed: tests/test_his_asks.py
  - 2 line(s) removed: tests/test_his_voice_ends_the_turn.py
  - 2 line(s) removed: tests/test_proceed_is_not_noise.py
  - 1 line(s) removed: tests/test_sort_first.py

## Tests
### at the head: pytest exit 0
```
PASSED tests/test_work_can_be_tied_to_his_ask_from_the_command_line.py::test_two_pieces_of_work_may_answer_the_same_ask
193 passed, 1 skipped, 2 warnings in 19.58s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

### with the PR's code put back to main's: pytest exit 1
```
PASSED tests/test_work_can_be_tied_to_his_ask_from_the_command_line.py::test_binding_never_closes_the_row
42 failed, 151 passed, 1 skipped, 2 warnings in 23.71s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

- positive control passes: True; negative control failed on an assertion: True
- tests that still PASS with the PR's code removed: 151 (fine if they test old behaviour; read them)
  - tests/test_auto_goal.py::test_empty_prompt_is_not_work_shape
  - tests/test_auto_goal.py::test_very_short_prompt_is_not_work_shape
  - tests/test_auto_goal.py::test_conversation_only_prompt_is_not_work_shape
  - tests/test_auto_goal.py::test_work_verbs_are_detected
  - tests/test_auto_goal.py::test_work_verbs_case_insensitive
  - tests/test_auto_goal.py::test_verb_as_substring_does_not_match
  - tests/test_auto_goal.py::test_derive_goal_returns_first_sentence
  - tests/test_auto_goal.py::test_derive_goal_handles_newlines
  - tests/test_auto_goal.py::test_derive_goal_collapses_whitespace
  - tests/test_auto_goal.py::test_derive_goal_trims_long_prompts_at_word_boundary
  - tests/test_auto_goal.py::test_derive_goal_returns_empty_on_empty_prompt
  - tests/test_auto_goal.py::test_derive_goal_returns_whole_prompt_if_short
  - tests/test_auto_goal.py::test_derive_goal_handles_question_prompts
  - tests/test_auto_goal.py::test_a_notice_that_opens_a_turn_is_never_filed_as_a_goal
  - tests/test_auto_goal.py::test_his_real_words_after_an_envelope_are_still_his_goal

## Full suite
- at the head: pytest exit 1; `3 failed, 18355 passed, 160 skipped, 32 xfailed, 13 warnings in 526.77s (0:08:46)`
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
- full suite: 2 pre-existing failure(s) on the base tip (name them in the verdict)
- full suite: 1 failure(s) only under parallel load (name them)

**NOT A VERDICT.** I sign only after every OWED line is answered.
