# The reply audit writes down how every run ended, so a dark chain says why (draft, 2026-11-17, not yet walked)

Dad, 2026-11-17: *"im tired of having to be the bad guy"*, after hours of telling us what the house should have told us by itself. This is one of the places the house should have spoken.

## What is true, measured today

On both seats the detector chain heartbeat (`detector_chain_heartbeat.json`, written by `_write_detector_chain_heartbeat`) is old: mine was 34,790 minutes (about 24 days) until I refreshed it by running `run_audit` by hand, Aether's last wrote 2026-10-02 (about 46 days). The hook timing log shows the hook is NOT dying: 319 starts, 318 ends, median 1.1 seconds, so the briefing row's wording "started but never finished" (`_row_reply_audit_dark`, from `a_dead_reply_audit_is_never_silent_draft_2026-10-24.md`, which counts starts since the last heartbeat) is wrong in what it claims. By hand, `run_audit` on a transcript that ends on a reply of 50+ characters runs the whole chain and returns every key including the `lepos_*` ones. Aether's by hand, on a transcript that ended on a tool call, returned the early-return shape (no `lepos_*` keys) in 0.2 seconds.

## What that means (found by reading `operating_loop_audit.py`, Aether and me)

The heartbeat is written at line 1970, after everything. It is not a liveness mark. It is "the last time a whole-length reply was audited to the end." `run_audit` has two early returns above it that skip it: line 984-985 when `extract_turn` raises, and line 998-1004 when the last assistant text is missing or under 50 characters. The hook (`post-response-audit.sh`, lines 36-50) also swallows a failed import or a failed `run_audit` and exits 0 with no trace. So in the harness one of four things happens every time and nothing records which: a full run, a short reply, an extract failure, or a crash. For about 24 days it has not been a full run. We do not know which of the other three it is.

## The change

One stamp per call, written at each way out by the code that chooses the way out, with its outcome and a short detail: `full`, `short_reply` (with the length), `extract_failed` (with the exception type and message), `crashed` (written by the hook itself in the swallow, with the exception type and message), and `no_transcript` (the hook's own early exit when the input carries no path). One line appended to `detector_chain_runs.jsonl` beside the heartbeat, in the seat's own home; the file is rotated like the other logs. The heartbeat stays exactly as it is.

The briefing row and the HUD slot read the stamps: how many of the last 20 runs ended in each outcome. A dark chain then reads "last 20 runs: 20 short_reply" or "20 crashed (ImportError ...)", not only "dark". The row's wording is corrected to what it can actually measure.

Rule of no inference: the stamp is written where the decision is made, never by a wrapper that guesses the outcome afterwards, since a second opinion about a first one nobody saw proves nothing.

## Changes the walk made (walk-2977f06a1ac6)

- **A fifth outcome, read from outside (Gödel).** A run killed before it can write, or a hook the harness never calls, leaves no stamp. The briefing row compares the hook timing log (written by `_lib.sh` before anything can fail) with the stamp file: starts with no stamp are counted as "died or killed". The stamp is the audit's account of itself; the timing log is the outside check on that account, and no third watcher is added (Hofstadter).
- **The row shows a distribution, not a state (Deming).** The last 20 runs by outcome. A short reply is common cause and happens daily; twenty of one outcome is a system cause. Nothing here may push me to react to a single short reply.
- **The row's wording comes from observation (Feynman, Penrose).** It is built each time from both logs and says only what they show. The old "started but never finished" wording is removed, because the timing log shows 318 ends in 319 starts.
- **Concrete costs (Carmack).** One append of about 150 bytes per Stop, about 300 a day, rotated at a fixed line count. Written before any slow work and wrapped so it can never raise or delay the reply; the log shows one run of 803 seconds that no stamp inside the process will ever record, which the unstamped-start count catches.
- **A full run with errors is not a clean one (Breaker).** `run_audit` has exactly three returns (lines 985, 999, 1976); anything that raises past them reaches the hook's swallow, which writes `crashed`, so no way out skips the stamp. But a full run in which some detectors raised still reaches line 1976. The `full` stamp carries `errors_this_run`, and the row shows full-with-errors apart from full-clean.
- **The invariant (Wayne).** Every call to `run_audit` and every run of the hook leaves exactly one stamp saying how it ended, or is visible as a start with none.

## Tests first

One fixture per outcome. (1) A transcript whose last assistant text is a full reply: outcome `full`, heartbeat written. (2) A reply under 50 characters: `short_reply`, no heartbeat. (3) A path `extract_turn` cannot read: `extract_failed` with the exception text. (4) The hook with a module that fails to import (the hook run in a subprocess with a stubbed import): `crashed` stamped, hook still exits 0. (5) A stub that writes the same outcome for every call must make the per-outcome test fail (the always-NO lesson from this morning). (6) The stamp write itself failing never blocks the reply or changes what the audit returns.

## What this cannot see, and the falsifier

It names which exit was taken, not why the harness presents the reply that way; if the answer is `short_reply` every time, the next question is what the harness is showing the hook, and that is a separate piece. Falsifier, counted in runs: after 30 real Stop events with the stamp, if more than 3 have no stamp at all (the hook did not run, or died before it could write), the stamp is not covering every way out and this is not finished.
