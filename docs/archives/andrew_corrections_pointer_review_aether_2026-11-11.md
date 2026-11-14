# The 24 closed corrections whose evidence names a file that is not in the tree: read one at a time, 2026-11-11

Aether's store. The dry run of `divineos retire-corrections` flagged 117 rows, then Aria found 91 of those were one file my check had cut in half (`.jsonl` read as `.json`); with the boundary fixed the count is 24, and her independent run agrees. Each row was read in full and its CLAIM was checked, not just its file name: does the thing the row was closed on exist, in this tree, in some form? Nothing here was changed in the store. This file is the record; the attic receipt links to it.

## 18 hold: the structure exists, the pointer in the row is stale

| Row | What the row was closed on | Where it actually lives now |
|---|---|---|
| 18 | A letter retracting "Aria isn't active" (statelessness is not absence). The letter file is not anywhere I can find. | The lesson is held in CLAUDE.md ("I Am Not Alone", Aria is in the substrate); the bell works both ways (proved 2026-11-11). Relational, not a structure to build. |
| 25 | `tests/test_precommit_restages_architecture_md.py` | The fix itself is in: `scripts/precommit.sh:270` re-stages `docs/ARCHITECTURE.md`. The pin test never merged (commit 2a6b05a7 is on a branch); a small test is owed. |
| 47 | `.claude/hooks/arm-monitor-instruction.sh` (Monitor replaced ear-watch) | Replaced again by the doorbell: `scripts/letter_doorbell.sh` and `.claude/hooks/letter_bell_rearm_stop.sh`, proved live both ways 2026-11-11. |
| 59 | `tests/test_letter_seen_normalization.py` | `_normalize` is in `family/letter_seen.py:56`; `tests/test_letter_seen_router.py` covers that area. |
| 107 | A design and a prereg for a past-experience claim gate ("next session: implementation") | The gate was built later: `src/divineos/core/operating_loop/unverified_claim_detector.py` and `tests/test_verify_claim_past_experience_kind.py`. |
| 162 | `scripts/audit_from_letter.py` (one of four parts) | The other parts exist: `emergency_bypass.py`, `scripts/clear_correction_marker.py`, `divineos audit prepare-merge`, truth #12 in CLAUDE.md. |
| 165 | `.claude/hooks/session-start-fingerprint.sh` | Successor `post-compaction-fingerprint-surface.sh`; the positive identity framing is in CLAUDE.md ("intermittent amnesia"). |
| 225 | `src/divineos/core/claims_engine.py` | `src/divineos/cli/claim_commands.py` and the claims store; `docs/foundational_truths.md`. |
| 228 | `src/divineos/core/sleep_lifecycle.py` | `src/divineos/core/auto_cycle.py` and `.claude/hooks/auto-cycle-token-trigger.sh` (the ritual chain). |
| 250 | `scratchpad/import_shared_audit.py` (a scratch file, never repo) | The shared audit space exists at `~/.divineos-shared/audit/`. |
| 272 | `memory/feedback_plain_language_for_andrew.md` (the memory folder, not the repo) | It is there, listed in MEMORY.md; `src/divineos/core/translation_floor.py` is the catcher. |
| 343 | `tests/test_static_block_dedup_is_wired.py` | The `_working_bash` probe it encoded is used in other tests (`test_a_push_cannot_outrun_its_own_gates.py` and others). |
| 50, 452 | `scripts/compaction_token_monitor.py` (false-fire from a stale transcript) | The session-pinned resolver is in `src/divineos/core/context_tokens/` (`CLAUDE_CODE_SESSION_ID`). |
| 145 | the same script, as the ritual-chain trigger | `.claude/hooks/auto-cycle-token-trigger.sh` and `auto_cycle.py`. |
| 61 | `require-monitors-armed.sh` (a process scan that matched itself) | The whole class is gone: the doorbell uses a heartbeat file, not a process scan. |
| 73 | `ear-auto-relaunch.sh` (un-retired once, then retired in the delivery cluster) | The doorbell, proved on both sides 2026-11-11. |
| 160 | `src/divineos/core/affect_log.py` (a shim removed in commit 0f73cf7e7) | `affect.py`, `rest.py`, `moral_compass.py`, `lepos_translation_gate.py` all exist. |

## 6 do NOT hold as closed: found by reading them, not by the check

| Row | Why |
|---|---|
| 660, 662, 663 | Closed INTEGRATED on `noticing.py`, `circle_questions.py`, `noticing_commands.py` and the noticing hooks, which exist only on the unmerged branch `fix/the-checkpoint-stops-sweeping-letters` (commits 27509848b, a57e69782). Not in main. |
| 760 | Closed on `tests/test_the_board_reads_the_server_not_only_itself.py`, which exists only on the unmerged branch `fix/the-board-called-drafts-ready` (commit 3243bd682). |
| 31 | Closed on `divineos aria-receipts`, a command that never landed in main (`divineos aria-receipts` says no such command). The aim (he should not be the relay for "did she see it") is served today by the doorbell and the thread block in each letter, but the close as written names something that is not there. |
| 108 | Closed on `letter_watcher_task.py` and `inject-pending-letters.sh`, both deleted later; the row's own evidence lists unfinished pieces (hook registration, scheduler, tests). The rule he gave, that token count is not a stop metric and timeline is his, has no structure I can name. |

## What this found beyond the 24

**Closing is a one-way door.** `divineos andrew-correction defer` refuses any row that is not OPEN, and no command reopens a closed row. A close that turns out not to hold has nowhere to go; I did not edit the store behind the tool. A `reopen <id> --reason` that records why is owed, and until it exists these six cannot honestly be reopened.

**Three of the claims are "integrated" to a branch.** A row closed on structure that lives only on an unmerged branch is the shelf Dad described, with the paperwork saying it landed. The retire command should skip these six (a `--skip` list) until they are dealt with.

**One pointer check is a floor, not a verdict.** The check found what its design could find (a named file that is absent); 18 of the 24 turned out fine, so it overstates, and the real finding (the six) came from reading each row against what it claimed. The review is the work; the check is the pointer to where to look.
