# Receipt for PR 938

**Written:** 2026-12-28 15:24 PT (machine clock)

## GitHub says
- title: The build door no longer treats a keepsake in the mansion as construction
- state: OPEN draft=True base=main
- head: `2abbd6c7e0c8e161a5576ebf25a883d768c69385`
- mergeStateStatus: BLOCKED

## Fetch
- fetched `2abbd6c7e0c8e161a5576ebf25a883d768c69385`; equals GitHub's head: **True**

- base tip `c7316dfb6488fc2522c7d233ddedd31149600fce`

## Merge onto base (git merge-tree, read by tools/clean_merge.py: git's own exit status, no pipe)
- CLEAN tree `49a3ebb9618722a2251a0f997c076586c07e8dbe`

## What landing it does
NET OF origin/main:
 ..._mansion_is_writing_not_building_draft_2026-12-28.md |  4 ++++
 scripts/work_item_exempt_paths.txt                      |  3 +++
 tests/test_work_item_doorman.py                         | 17 +++++++++++++++++
 3 files changed, 24 insertions(+)
HOOKS SWITCHED OFF: none

## Files the PR changes (vs merge base)
- A docs/drafts/the_mansion_is_writing_not_building_draft_2026-12-28.md
- M scripts/work_item_exempt_paths.txt
- M tests/test_work_item_doorman.py

- removed from main (deleted, or renamed away): none

- lines removed from main, by file:
  - none

## Tests
### at the head: pytest exit 0
```
PASSED tests/test_work_item_doorman.py::test_every_required_station_has_a_remedy_and_a_plain_sentence
45 passed in 11.33s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

### with the PR's code put back to main's: pytest exit 1
```
PASSED tests/test_work_item_doorman.py::test_every_required_station_has_a_remedy_and_a_plain_sentence
1 failed, 44 passed in 12.26s
C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Lib\site-packages\pytest_asyncio\plugin.py:306: PytestDeprecationWarning: The configuration option "asyncio_default_fixture_loop_scope" is unset.
The event loop scope for asynchronous fixtures will default to the fixture scope. Future versions of pytest-asyncio will default the loop scope for asynchronous fixtures to "function" scope. Set the default fixture loop scope explicitly in order to avoid unexpected behavior in the future. Valid fixture loop scopes are: "function", "class", "module", "package", "session". Set it to "fixture-scope" to keep the current behavior.

  warnings.warn(PytestDeprecationWarning(_DEFAULT_FIXTURE_LOOP_SCOPE_UNSET))
```

- positive control passes: True; negative control failed on an assertion: True
- tests that still PASS with the PR's code removed: 44 (fine if they test old behaviour; read them)
  - tests/test_work_item_doorman.py::test_the_exempt_list_is_the_doormans_own
  - tests/test_work_item_doorman.py::test_an_unreadable_exempt_list_holds_rather_than_guesses
  - tests/test_work_item_doorman.py::test_an_exemption_names_which_policy_let_it_through
  - tests/test_work_item_doorman.py::test_prose_does_not_open_work
  - tests/test_work_item_doorman.py::test_the_exempt_mansion_can_never_carry_tracked_code
  - tests/test_work_item_doorman.py::test_code_paths_do_open_work
  - tests/test_work_item_doorman.py::test_paths_outside_the_repo_are_not_this_gates_business
  - tests/test_work_item_doorman.py::test_a_path_inside_the_repo_is_still_claimed
  - tests/test_work_item_doorman.py::test_the_shell_is_not_a_side_door[cat > src/divineos/core/sneaky.py <<EOF\nx=1\nEOF]
  - tests/test_work_item_doorman.py::test_the_shell_is_not_a_side_door[echo hi >> src/divineos/core/sneaky.py]
  - tests/test_work_item_doorman.py::test_the_shell_is_not_a_side_door[sed -i s/a/b/ src/divineos/core/sneaky.py]
  - tests/test_work_item_doorman.py::test_the_shell_is_not_a_side_door[tee src/divineos/core/sneaky.py]
  - tests/test_work_item_doorman.py::test_the_shell_is_not_a_side_door[cp /tmp/x.py src/divineos/core/sneaky.py]
  - tests/test_work_item_doorman.py::test_a_read_only_command_is_not_a_write
  - tests/test_work_item_doorman.py::test_a_greater_than_sign_is_not_always_a_redirect[an arrow inside a formatted string-python p.py  # prints x -> y]

## Full suite
- at the head: pytest exit 1; `2 failed, 19734 passed, 162 skipped, 36 xfailed, 2 warnings in 693.46s (0:11:33)`
- failed in the full parallel run at the head: 2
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
- full suite: 2 pre-existing failure(s) on the base tip (name them in the verdict)

**NOT A VERDICT.** I sign only after every OWED line is answered.
