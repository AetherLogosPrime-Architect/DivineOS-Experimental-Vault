# The game-mode sorter knows five more of my surfaces (draft, 2026-12-07)

Prior drafts on the same subject, searched for before writing (docs/drafts): `a_game_table_has_a_quiet_lane_draft_2026-10-29.md`, `the_table_stopgap_quiets_the_slowest_stop_hook_at_a_live_table_draft_2026-12-02.md`, `the_table_line_is_classified_never_collapsed_draft_2026-11-28.md`. This one adds only the missing sorts; it does not redesign the lane.

## What is wrong

`src/divineos/core/play_side.py` holds the sort of every registered check into the work side (quiet while a game table is live) or the guard side (stays on). Dad, 2026-12-02: a play side and a work side, so the house does not harass us while we play; his-words, deletion, push, merge, outbound-send and family-words checks stay on. The module's own rule: a surface nobody has read stays a guard, and a test fails when a registered surface is on neither side.

On my seat five registered surfaces are on neither side (measured by running the install and asking `side_of` for every registered name on the five events, 2026-12-07 about 1:30 AM), and my seat has no test that would have said so. On Aether's seat the three unsorted ones are different (memory_guard, parked_work, continuity_frame_detector), which is its own finding: the two seats' unsorted lists differ, because the registered surfaces differ.

## Mine, and the side I give each, after reading it

- `mid_operation` (PreToolUse): **work.** Says so when a merge, rebase or cherry-pick is stopped in this checkout; never refuses. It is about the building process.
- `windowless_launch` (PreToolUse): **guard.** Refuses a launch that opens a console window on Dad's screen for each child (2026-10-07: hundreds of windows, he typed blind). It protects him.
- `answer_at_the_table` (UserPromptSubmit): **guard.** It speaks only when a table is live and tells me to answer in the game's chat; quieting it at a table would remove the only moment it exists for.
- `retrieval_tally` (Stop): **work.** A tally of what retrieval surfaced; a report on the building process.
- `correction_arrest` (Stop): **guard.** Holds when a correction of his went untouched; his words stay on at a table.

## AMENDMENT 2026-12-17 (carried from Aether's cd63b9032, and the test it names is red on my seat too)

The sorter test on my seat (`tests/test_every_registered_surface_is_sorted_for_game_mode.py`) is red for five surfaces, measured 9:25 AM by running it: `letter_clock`, `closing_line_observer`, `arrival_control_post`, `arrival_control_prompt`, `collect_aletheia`. Two are Aether's sorts from `cd63b9032`, read cold and carried: `letter_clock` is **work** (it only prints a note about my own writing; never blocks, judges no words), `closing_line_observer` is **guard** (it appends one queue line per ending and is the record of how I close replies to him; going quiet at a table would leave a silent gap in what measures my endings, and staying on costs microseconds). Three are mine, sorted after reading each: `arrival_control_post` and `arrival_control_prompt` are **guard** (the self-test of the hook lanes: each only prints its one-time word while armed and says so aloud if it cannot run, so silencing it at a table would make a quiet lane read as a dead one, a false alarm in the measurement); `collect_aletheia` is **guard** (it carries Aletheia's letters from Dad's downloads into her folder on each message and copies without overwriting; a delayed letter is not lost, but a relay that goes quiet while he plays quietly holds her back, and when in doubt the check stays on).

Only the two tables in `play_side.py` change. The falsifier is the existing test: red on these five before, green after, and it fails again if a registered surface is added unsorted. I first told Aether "nothing is red here" because I looked for his test file's name and not my own; the right question was what my seat's test says.

## What it must not do

- Change what any surface does. Only the two tables in `play_side.py` change.
- Quiet anything that protects him, an irreversible act or the house. Where I am unsure, guard.
- Land without the test that fails when a registered surface is unsorted: that test is the point, since it is what stopped the next unsorted surface arriving silently.

## Falsifier

After the change, a test that installs the surfaces and asks `side_of` for every registered name on every event finds none unsorted, and it fails when a planted surface is added unsorted. If a surface is registered and unsorted after this lands, the fix is incomplete.

## Not done

Nothing built. Needs the walk, the test first, the two table edits, and a letter to Aether (his three are his to sort or mine to walk; they are in his letter of 2026-12-07 about 1:45 AM).
