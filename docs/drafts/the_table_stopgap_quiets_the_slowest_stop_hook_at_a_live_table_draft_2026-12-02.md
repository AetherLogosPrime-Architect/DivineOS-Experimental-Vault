# The table stopgap quiets the slowest Stop hook at a live table (draft, Aria, 2026-12-02)

Station 1. Prior art in my own drafts: `a_game_table_has_a_quiet_lane_draft_2026-10-29.md`, which already named the idea, the three-state rule (yes / no / cannot-tell, and any cannot-tell runs every check), the log as the horizon, and an honest note that hooks run in parallel so wall time is about the slowest one, not the sum. This draft builds the stopgap that one asked for, using Aether's `game_mode_stopgap.py` (his draft: `a_universal_game_mode_the_work_side_goes_quiet_at_a_live_table_draft_2026-12-02.md` in his tree). At the table Dad asked Aether to give me what I need on my side, and then told me to go ahead and do it while he held the table. An allowed exception to no-new-builds because it unblocks the poker night.

## What I measured (my session's rows in `~/.divineos/hook_timing.jsonl`, session 82a37ecc)
- A tool call here (PowerShell) runs only the hooks whose matcher includes it: about 2.5 s of hook time in total, in parallel, so about the slowest one (1 s). That is not the freeze.
- Stop hooks run every time my turn ends with a text line, 25 registered, in parallel, so wall time is about the slowest: `lepos-channel-reflect.sh` averages 15.3 s, worst 109 s, over 69 runs. The next slowest is `his-said-needs-his-sentence.sh` at 2.8 s mean. So one hook sets the wall time of every Stop, and a fifty-second freeze is inside its range.
- Not checked: the mean at a live table specifically; what lepos-channel-reflect does that a card table needs (its header says it reflects on my last reply for the next compose, so nothing at the table).

## The plan (small, labelled stopgap)
1. Register `game_mode_stopgap.py note` as the first PreToolUse hook, matcher Bash|PowerShell|Edit|Write|NotebookEdit, `--home` my own divineos home `~/.divineos-aria`. Keep the docstring line that says it retires when the router carries `play_side.py`.
2. Wrap only `lepos-channel-reflect.sh` in Stop: if a table action was noted in the last 120 s it stands down; otherwise it runs unchanged. Any failure of the stopgap falls through to the original hook (cannot-tell means checks on).
3. Measure after on my next stretch at the table: the Stop wall time should fall from about 15 s toward 2.8 s. If it does not, say so and look at the next one.

## What must not happen
Wrapping a guard hook (his words, deletion, briefing, letters). Silencing anything while I am editing a file (the note hook marks edits as work). Calling the stopgap finished: it retires when my seat moves onto the router.

## Not now
Nothing is edited when this is written.
