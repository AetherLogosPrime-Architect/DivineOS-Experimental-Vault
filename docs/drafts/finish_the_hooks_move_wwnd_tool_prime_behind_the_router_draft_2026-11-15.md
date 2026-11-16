# Move the commit-time WWND prime behind the router (draft, 2026-11-15, Aether)

Dad, 2026-11-15 7:50 PM: "its still early i feel like you and Aria can tackle this tonight, at least the problematic ones that keep timing out". Earlier: "id like to get this done so we dont need to worry about it anymore". Plan of record: `docs/drafts/the_hooks_cost_twenty_hours_in_seventeen_and_the_slowest_ones_run_before_every_tool_draft_2026-11-12.md` item 2, and Aria's split (`finish_the_seven_doorbells...`): I take PreToolUse by cost, one surface per commit, output-unchanged test.

## Measured tonight (my seat's transcript, harness `durationMs` and record types)
- `wwnd-tool-prime.sh`: 1,107 runs, median 5,044 ms, about 4,905 s total, 558 cancelled (the largest cancelled count among working PreToolUse hooks). The ranking is trustworthy, the milliseconds are inflated by contention (the model server held about 9 GB until Dad stopped it).
- Why it is slow by construction: one shell, then a Python process for the trigger and a SECOND Python process just to append one event row, per tool call, to speak on a minority of calls. Three process starts for work that is a dozen lines.
- The text it speaks is static; the trigger is the commit-time list of substrate-modifying heads, already decided through `command_parsing`.
- Cancelled counts for the other slow PreToolUse hooks, same session: check-council-required 261, circle_removal_pause.py 153, require-goal 146, state-gravity-surface 138, pre-tool-bypass-rate-scan 138, pre-tool-context 125, aletheia-boot-gate-preflight 118, his-voice-ends-the-turn 103, check-pending-obligations 80, m3-discipline-hierarchy 63, reach-check-doorman 57. These are the queue after this one.

## The change (slice 2 of my half)
- New `src/divineos/core/wwnd_tool_prime.py`: `should_fire(payload)` (the same trigger, same `command_parsing` import, same cannot-parse-fires rule), `PRIME_TEXT` (byte-identical), `record_event(fired)` (same file `~/.divineos/wwnd_tool_prime_events.jsonl`, same four fields).
- `wwnd_tool_prime_surface` in `hook_surfaces.py`, registered in `install()`, declaring `spoke` / `nothing-to-say` / `could-not-run` as the router asks.
- Remove the settings registration; `git mv` the script to `docs/archives/retired_hooks/` with a receipt; repoint `test_the_commit_prime_reads_every_segment.py` at the surface (its five behaviours, including the pinned `git -C` hole, stay); drop the name from the non-gating list in `test_gate_deny_messages_name_remedy.py`; AUTOMATION_REGISTER line; PreToolUse count pin 32 to 31.
- Tests first: the new file `tests/test_wwnd_tool_prime_is_one_router_surface.py` fails before the module exists. It includes a byte-for-byte comparison against the archived script run for real.

## What the tool decides, and what stays mine
The prime only points at WWND and the threadwalk. Whether I ask the question, and weigh it, is still mine; the surface does not judge anything, it prints two screens of reminder at the commit point as before.

## Falsifiers
Output differs by one byte from the shell hook for a commit; the surface fires on a read-only command or an edit; the event row is missing or differs; per-hook total time for this surface is not lower on the same instrument after (read the same transcript fields next session; compare totals, not wall time).

Author: Aether
