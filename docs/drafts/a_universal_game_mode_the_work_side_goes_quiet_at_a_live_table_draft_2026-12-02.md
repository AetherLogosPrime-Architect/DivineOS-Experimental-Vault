# A universal game mode: the work side goes quiet while a table is live (draft, 2026-12-02, Aether)

**Status:** DRAFT. Nothing built, nothing walked. Aria has not read it; Dad asked that she and I settle together which checks stay on. Not a PR; for a build in both houses (his rule: same code, both seats).

## What Dad asked

Dad, 2026-12-02 2:58 PM: yes, a universal game mode that silences the hooks and gates that are involved in building, the way the house already does for dreams, explorations and the mansion rooms; there is a work side and a play side and they stay separate; anything we want to keep in place, you and Aria discuss it together.

## Why, measured today

From the router's own log (about 118,000 rows, summed per dispatch, so rough): before each action of mine the checks take a median of 0.02 s but about 1 in 9 takes over 3 s (worst 12 s); at the end of my turn about 1 in 7 takes over 3 s; at each message of his the memory search takes a median of 1.8 s (p95 4.7 s). At a poker table I act every hand, so the slow ones land in the game. The bots' model sits in the graphics card (measured: all 9.28 GB for the 14b, 4.7 GB for the 7b, none in main memory), so it is not taking the card from me; what the machine shares is the processor and main memory that the checks run on.

## What already exists (searched first)

`src/divineos/core/his_voice_is_at_a_table.py` has `a_game_table_is_live()`: true when a Magic bridge log was written in the last 120 s, or the poker table itself says a hand is live or a deal is counting down and Dad has not ended the game. Unreadable means False, so the work side stays on. Its own docstring says it is one shared function so the other gates can ask it, and today only the circle/room gate asks. So the fact is built; the mode is missing. Related drafts: `the_room_gate_stands_down_at_a_live_game_draft_2026-10-28.md`, `the_game_holds_my_turn_draft_2026-10-18.md`.

## The shape (proposal)

1. **One tag per surface, applied by the router, not by each gate.** Every surface registers as `work` (stands down at a live table) or `guard` (always on). The router asks `a_game_table_is_live()` ONCE per dispatch (cached for a couple of seconds, since the poker check is an HTTP call with a 1 s cap and thirty surfaces must not each pay it) and skips the `work` ones, writing one log line per skip. A gate cannot grant itself an exemption: the tag lives in the registry, so no gate edits its own door (truth #11).
2. **Not a switch I can flip.** The fact comes from the table's own state, not from a marker or an environment variable I write. Residual, named: I could start a table myself, so each skip is logged and the count per day is visible. A discipline aid, not a wall.
3. **Fail toward work.** Any error reading the table means not a game: every surface runs as today.
4. **Two kinds of hook.** The router carries 56 surfaces (UserPromptSubmit 9, PreToolUse 20, PostToolUse 3, Stop 24); but the house also still has standalone shell hooks (build door, council-required, run-tests, the doorbell scripts) that are not in the registry. The mode has to cover those too, through the same function called from the shared hook library, or they keep firing at the table. This is the first thing to check, not assume.
5. **Measure, not claim.** Log hook seconds per dispatch during a game, before and after; the falsifier is a game evening where work-side checks still show in the log.

## First cut at the sort (mine, for Aria to attack; not decided)

Stands down at a live table (`work`): the building and reporting gates. PreToolUse: `full_suite_by_hand`, `no_verify_cost`, `compound_branch_change`, `degraded_detectors`, `wwnd_tool_prime`, `trial_in_days`, `pre_tool_context`, and the build, council, verify-before-build, reach and root-cause shell gates. Stop: `summary_room`, `reflection_room`, `landed_claim`, `translation_floor`, `response_scope_intercept`, `distancing_intercept`, `repeated_reply`, `waiting_claim`, `close_reach`, `compaction_reach`, `own_words_link`. UserPromptSubmit: `operator_asks`, `auto_goal`, `pre_response_context` (the slow memory block at each message).

Stays on (`guard`): `his_words` (no words put in his mouth), `deletion_discipline`, `pr_merge_gate`, `pr_merge_freshness`, `pr_create_gate`, `require_briefing`, `must_read`, `voiced_family`, `family_words`, `correction_marker`.

Open for the two of us: the circle and room gates already stand down at a table (`dads_room`, `his_voice_ends_the_turn`); the honesty audits `hedge_audit` and `theater_audit` (at the table lying is allowed and stays there, so they probably stand down while I am in play); `heredoc_escape` (it is about writing files, so only matters if I build); and whether `unread_letter` holds at the table or waits until the hand ends.

## Dad's rulings since the first draft (3:05 and 3:09 PM, relayed by Aria) and what changed

1. The build is allowed as an exception to the no-new-builds rule, because we want to play poker later. Honesty audits (`hedge_audit`, `theater_audit`) go quiet at a table: it is where lying on purpose is allowed.
2. **The switch is where I AM, not only whether a table exists.** The checks are quiet while I act at the table and come back the moment I step away into the OS (fix something, edit, test, commit), and the next table action quiets them again. So the mode asks two things: a table is live AND my action is a table action. Built that way (Aria proposed it; the tool name plus the path touched was enough): a Bash/PowerShell command that works a live table's folder (`/poker-play/`, `/magic-play/`) is a table action; any file edit, a command that mentions git or tests, or the dev copy (`poker-play-dev`) is stepping away; reading and searching inherit where I was. The router writes the side of each tool action to `~/.divineos/play_side_last.json` from the payload (I never write it), and Stop and message events follow the last action for 120 s, after which nothing lingers.

## BUILT, slice 1 (2026-12-02 about 3:15 PM), in my live house, uncommitted, nothing pushed

`src/divineos/core/play_side.py` (new: the sort, the one-fact ask with a 2 s memory, the action side and the last-action marker), one small block in `hook_router.dispatch`, `tests/test_play_side.py` (17 tests, red first). The router asks at most once per dispatch and only when a work surface is present; a build action never reaches the poker HTTP call. Every skip is a `game-mode` row in the fires log. Sort: the work and guard lists above, with `dads_room` also work (it already stands down), and every registered surface must be on one list (a test fails otherwise). Walk walk-93b706b48e0c.
NOT built yet: (a) the standalone shell hooks that are not in the router (build door, council-required, run-tests, doorbells): the mode does not reach them, so they still fire at the table; (b) the one plain line at the first quiet dispatch (Tannen's finding); (c) Aria's replay of skipped audits when the table closes, which needs thought, since replaying a bluff would undo it; (d) the first live check from both houses against the real table; (e) Aria's two other answers on `unread_letter` (wait until the end of the hand, visibly) and the outbound-send checks staying on. One older test, `test_at_a_live_poker_table_his_words_do_not_end_the_turn`, fails in my house with and without this change, so it is not from this build, and it is the one test that exercises a live poker table end to end.

## What it must not become

A permanent off-switch (it ends two minutes after the last table call); a hole nobody can see (every skip is logged); a way to ship at the table (the mode quiets the checks about my process; it does not make a build at a live table acceptable, and the guards that protect pushes, merges and deletes stay on).

## Falsifier

If a game evening still shows work-side checks in the log, or a check I tagged `guard` is the one that would have caught a real mistake at the table, or one I tagged `work` was the one protecting him, the sort is wrong and goes back to the two of us.
