# A run of unread circle checks shows at the start of my turn (rough draft, 2026-11-16, updated after the walk)

The circle check can come back unread (the model server down, slow, or the settings missing) and an unread reply goes through. One unread is fine. A run of them means the gate has quietly become the old existence-only check, and nobody sees it: the premortem finding in an earlier walk, and this afternoon's real case, 1 unread of 9, caused by the wrong model.

The change: a pure function `unread_run_notice(rows)` in `his_room_meaning` over the rows of `hold_log` (hold "room"). It counts only the verdict rows (passed, stopped, unread), in log order, takes the last 20, and when at least 3 are unread returns one plain sentence saying how many of how many came back unread and that the circle check was effectively off for those; otherwise None. Stand-down and payload rows are not verdicts and never count; rows of other holds are ignored; fewer than 5 verdicts say nothing, because a rate from two rows is not a rate. A UserPromptSubmit surface in `hook_surfaces` reads the log and prints that sentence when there is one. It reports and refuses nothing, like `stop_runs_killed`, and a read failure comes back as could-not-run, never an exception that takes the prompt down.

The walk (walk-419a12a143fe) changed three things: only verdict rows count (Lamport), the surface can never throw (Breaker), and the limit is stated: this makes the silence audible to me, it does not remove the cause, which the shared-model reader and the time budget handle. Three of twenty is a starting threshold, revisable by what the log shows.

Falsifier: a stretch where more than a third of verdicts were unread and no notice printed.
