# Receipt for PR 907

**Written:** 2026-12-31 09:33 PT (machine clock)

## GitHub says
- title: His asks stay open until live: sort opens the row, work binds to it, the doorman names it, standing needs a home
- state: OPEN draft=True base=main
- head: `ceff0cfb424012cea9a73d181cf4fa475016dfc7`
- mergeStateStatus: BLOCKED

## Fetch
- fetched `ceff0cfb424012cea9a73d181cf4fa475016dfc7`; equals GitHub's head: **True**

- base tip `4995fb9f6e80a164b5b8328dd6d5ac08333f7753`

## Merge onto base (git merge-tree, read by tools/clean_merge.py: git's own exit status, no pipe)
- CLEAN tree `b0ae8d0b7afabd1e1bd5043c798a4be461183fee`

## What landing it does
NET OF origin/main:
 ...very_file_has_holds_nothing_draft_2026-12-09.md |  25 +++
 ..._is_never_filed_as_his_goal_draft_2026-12-09.md |  20 ++
 ...ames_the_line_that_holds_it_draft_2026-12-09.md |  28 +++
 ...names_where_it_was_built_in_draft_2026-12-09.md |  20 ++
 ...he_holds_line_sort_into_907_draft_2026-12-31.md |  21 ++
 ...doorman_names_his_open_asks_draft_2026-12-09.md |  20 ++
 ...at_of_his_is_still_not_done_draft_2026-12-09.md |  20 ++
 src/divineos/cli/his_commands.py                   |  52 +++++
 src/divineos/cli/work_item_commands.py             |  45 ++++
 src/divineos/core/auto_goal.py                     |  42 +++-
 src/divineos/core/bypass_telemetry.py              |  15 +-
 src/divineos/core/his_asks.py                      | 233 ++++++++++++++++++++-
 src/divineos/core/station_marks.py                 |  90 +++++++-
 src/divineos/core/work_item_doorman.py             |  57 +++++
 ...a_build_sort_opens_the_request_row_by_itself.py | 128 +++++++++++
 tests/test_a_line_every_file_has_holds_nothing.py  | 124 +++++++++++
 ...a_standing_sort_names_the_line_that_holds_it.py | 191 +++++++++++++++++
 ..._a_standing_sort_names_where_it_was_built_in.py | 157 ++++++++++++++
 tests/test_auto_goal.py                            | 117 +++++++++++
 tests/test_bypass_telemetry.py                     |  15 ++
 tests/test_his_asks.py                             |  19 +-
 tests/test_his_voice_ends_the_turn.py              |  14 +-
 tests/test_no_gate_teaches_the_no_fix_escape.py    |  11 +-
 tests/test_proceed_is_not_noise.py                 |  28 ++-
 tests/test_sort_first.py                           |  13 +-
 tests/test_station_marks_his_word.py               |  10 +-
 ..._names_his_open_asks_beside_the_bind_command.py | 101 +++++++++
 ...est_the_night_names_how_to_see_his_open_asks.py |  69 ++++++
 ...can_be_tied_to_his_ask_from_the_command_line.py | 116 ++++++++++
 29 files changed, 1774 insertions(+), 27 deletions(-)
HOOKS SWITCHED OFF: none
IMPORTS OF MODULES THAT ARE NOT THERE: none

## Files the PR changes (vs merge base)
- A docs/drafts/a_line_every_file_has_holds_nothing_draft_2026-12-09.md
- A docs/drafts/a_machine_notice_is_never_filed_as_his_goal_draft_2026-12-09.md
- A docs/drafts/a_standing_sort_names_the_line_that_holds_it_draft_2026-12-09.md
- A docs/drafts/a_standing_sort_names_where_it_was_built_in_draft_2026-12-09.md
- A docs/drafts/carry_the_holds_line_sort_into_907_draft_2026-12-31.md
- A docs/drafts/the_doorman_names_his_open_asks_draft_2026-12-09.md
- A docs/drafts/the_night_asks_what_of_his_is_still_not_done_draft_2026-12-09.md
- M src/divineos/cli/his_commands.py
- M src/divineos/cli/work_item_commands.py
- M src/divineos/core/auto_goal.py
- M src/divineos/core/bypass_telemetry.py
- M src/divineos/core/his_asks.py
- M src/divineos/core/station_marks.py
- M src/divineos/core/work_item_doorman.py
- A tests/test_a_build_sort_opens_the_request_row_by_itself.py
- A tests/test_a_line_every_file_has_holds_nothing.py
- A tests/test_a_standing_sort_names_the_line_that_holds_it.py
- A tests/test_a_standing_sort_names_where_it_was_built_in.py
- M tests/test_auto_goal.py
- M tests/test_bypass_telemetry.py
- M tests/test_his_asks.py
- M tests/test_his_voice_ends_the_turn.py
- M tests/test_no_gate_teaches_the_no_fix_escape.py
- M tests/test_proceed_is_not_noise.py
- M tests/test_sort_first.py
- M tests/test_station_marks_his_word.py
- A tests/test_the_doorman_names_his_open_asks_beside_the_bind_command.py
- A tests/test_the_night_names_how_to_see_his_open_asks.py
- A tests/test_work_can_be_tied_to_his_ask_from_the_command_line.py

- removed from main (deleted, or renamed away): none

- lines removed from main, by file:
  - 3 line(s) removed: src/divineos/core/auto_goal.py
  - 2 line(s) removed: src/divineos/core/bypass_telemetry.py
  - 1 line(s) removed: src/divineos/core/his_asks.py
  - 3 line(s) removed: src/divineos/core/station_marks.py
  - 1 line(s) removed: tests/test_his_asks.py
  - 4 line(s) removed: tests/test_his_voice_ends_the_turn.py
  - 5 line(s) removed: tests/test_no_gate_teaches_the_no_fix_escape.py
  - 2 line(s) removed: tests/test_proceed_is_not_noise.py
  - 1 line(s) removed: tests/test_sort_first.py
  - 5 line(s) removed: tests/test_station_marks_his_word.py

## Tests
### at the head: pytest exit 0
```
PASSED tests/test_work_can_be_tied_to_his_ask_from_the_command_line.py::test_two_pieces_of_work_may_answer_the_same_ask
252 passed in 27.13s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

### with the PR's code put back to main's: pytest exit 1
```
PASSED tests/test_work_can_be_tied_to_his_ask_from_the_command_line.py::test_binding_never_closes_the_row
73 failed, 179 passed in 22.52s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

- positive control passes: True; negative control failed on an assertion: True
- tests that still PASS with the PR's code removed: 179 (fine if they test old behaviour; read them)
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

## Lines a window has since taken out (read each before signing)
- 9 line(s)
  - [aether] src/divineos/cli/work_item_commands.py: `help="The number of the ask of his this work answers (divineos asks lists them).",` (last touched 19df4023b 2026-12-14 Aria's belt carried onto my seat, and -)
  - [aether] src/divineos/cli/work_item_commands.py: `def bind(item_id: str, request_id: int, how: str) -> None:` (last touched 26e2d7e78 2026-12-14 His open corrections join the list the )
  - [aether] src/divineos/cli/work_item_commands.py: `"""Say which of his asks this piece of work answers.` (last touched acb8ced8e 2026-12-14 The skip is gone from the tie, and a ti)
  - [aether] src/divineos/cli/work_item_commands.py: `The one half of the station that is mine. Which ask the work answers` (last touched 26e2d7e78 2026-12-14 His open corrections join the list the )
  - [aether] src/divineos/core/work_item_doorman.py: `reaches me at the start of every piece of work. It is the WEAK half -- it` (last touched acb8ced8e 2026-12-14 The skip is gone from the tie, and a ti)
  - [aria] src/divineos/cli/work_item_commands.py: `help="The number of the ask of his this work answers (divineos asks lists them).",` (last touched 4a28b6573 2026-12-14 His newest words are at the door with t)
  - [aria] src/divineos/cli/work_item_commands.py: `"""Say which of his asks this piece of work answers.` (last touched 3fee4bc62 2026-12-14 The skip is gone from the tie, and a ti)
  - [aria] src/divineos/core/station_marks.py: `path.write_text(json.dumps({"request_id": int(request_id), "how": sentence}), encoding="utf-8")` (last touched 3fee4bc62 2026-12-14 The skip is gone from the tie, and a ti)
  - [aria] src/divineos/core/work_item_doorman.py: `reaches me at the start of every piece of work. It is the WEAK half -- it` (last touched 3fee4bc62 2026-12-14 The skip is gone from the tie, and a ti)

## Tests that touch what changed
- GitHub's own whole-suite run at this head: **passed** (draft-suite job 164130308093, exit code 0)
- test files that touch it: 33
- at the head: exit 0; `Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.`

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
- 9 added line(s) that a window has taken out: read each, do not sign past them

**NOT A VERDICT.** I sign only after every OWED line is answered.
