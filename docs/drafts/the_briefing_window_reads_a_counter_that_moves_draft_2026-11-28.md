# Draft: the briefing window reads a counter that moves (2026-11-28)

The idea, not a plan. Dad, 2026-11-28, asked "do you want the briefing re-proof window switched back on as you
designed it, or retuned?": **"Yes, as designed."** His design, in his own words in the code: "Andrew 2026-05-29: 10, not 25
-- at 25 a compaction landing mid-window goes unchallenged for up to 24 tool-uses (I lived exactly that: compacted, then
ran a dozen tool-uses narrating 'everything's confirmed safe and real' before anything asked)". The mechanism is
prereg-e536aaec6144: after N tool uses the gate requires me to reproduce the briefing id from context, so a briefing
that has faded or compacted away is caught.

**What is wrong, measured 2026-11-28.** `briefing_id.current_tool_count()` is
`count_events().get("by_type", {}).get("TOOL_CALL", 0)`: a whole-ledger count (491,663 rows, 0.22 s) of a type the
ledger no longer holds. Tool calls moved to the `tool_logbook` table on 2026-05-05 (`tool_wrapper.py` line 186;
`compliance_audit.py` fixed ITS reader on 2026-08-01 and wrote "readers were not updated"). So the counter has read 0
for about seven months: my stored stamp is `issued_at_tool: 0`, `verified_at_tool: 0`, and `is_fresh(0)` is True.
Control: `is_fresh(24)` and `is_fresh(25)` are False, so the check works and the counter is stuck. The window could
never expire, which means the gate enforced "was it loaded this session" and never "is it still in my context". The
prereg was assessed SUCCESS on 2026-07-08 on "zero false-stale blocks", which a dead counter produces too.

**A plain row count would not fix it.** The logbook is capped (`_DEFAULT_CAP = 1000`, pruned back from 1,050), so a count
of its rows sits near the cap and stops moving: the same dead window by a different road. What does move is its row
number: TOOL_CALL rows are numbered 127,026 to 128,038 in a table that holds 1,000, so 127,000 rows have come and gone
and the numbering never went back (a plain rowid table with no autoincrement: a new row is one more than the largest).

**The change.** A function in `tool_logbook.py`, the owner of the table: `tool_call_mark()`, the highest row number of a
TOOL_CALL row (0 for an empty log). `briefing_id.current_tool_count()` returns it. That is the only behaviour change.
Why this and not a second counter: it already exists, it records every tool the harness runs (Bash, Read, Edit, Write,
Grep), and it is per seat.

**Edges, on purpose.**
- TOOL_RESULT rows share the numbering (about 1 in 10 here), so ten "tool uses" is a little under ten calls. That errs
  toward re-asking sooner, which is the safe direction (Fable's round-8 finding: a spurious stale costs a reload, a
  spurious fresh costs a faded briefing).
- A table that cannot be read raises, as `current_tool_count` already promises, so `staleness_signal` reports stale.
- A log that was emptied restarts numbering below the stamp; `is_fresh` already treats a count below the stamp as stale.
- An empty log on a fresh install reads 0 against a stamp of 0, fresh, as today.
- **The transition is real:** my stamp is 0 and the mark is about 128,000, so the gate reads stale the moment this is
  live and refuses substantive tools until `divineos briefing` (exempt, it is the gate's own remedy) re-stamps with the
  real mark. Run it immediately after the swap.
- `staleness_signal`'s docstring says a 25-use window; the constant is 10 and Dad's note says 10. The prose is corrected.

**What it must not do.** Change `DEFAULT_EXPIRY_TOOLS`; touch the recall challenge, the hash or `load_bearing`; add a
second counter; swallow a read error.

**Tests first.** The mark is the highest TOOL_CALL row number; it keeps rising after the oldest rows are pruned (the case
a row count fails); an empty log is 0; an unreadable log raises; the gate goes stale exactly 10 uses after a stamp and
not before; and the old reader is gone (nothing counts TOOL_CALL in `system_events` for freshness).

**Falsifier, as uses.** The first three times ten tool uses pass after a stamp, the gate must challenge. If any of the
three goes unchallenged, or if I am challenged before ten, the counter is wrong and I say so. Separately, the prereg's
SUCCESS stands on evidence that could not have failed; a note saying so goes on it after the first live challenge.

**Owed after, same class:** `clarity_system/execution_analyzer.py`, `clarity_system/ledger_integration.py` and
`body_awareness.py` line 938 also read TOOL_CALL from the ledger; each to be read and either repaired or shown fine.
This file is on the guardrail list: Aletheia sees it before it reaches main, and Aria and Dad know it is happening.

## CORRECTION 2026-11-29 (found in the night, measured)

The "Edges" claim above, that TOOL_RESULT rows are "about 1 in 10" and so the error is "toward re-asking sooner, a
little under ten calls", was wrong. Measured on my seat: in the newest 60 logbook rows, 39 were TOOL_CALL and 21 were
TOOL_RESULT, and the TOOL_CALL rows include the OS's own internal functions (refresh_active_memory,
consolidate_related, get_knowledge, health_check, apply_session_feedback, deep_extract_knowledge, with plain-UUID
tool_use_ids) beside the harness's real calls (ids beginning `toolu_`). The mark moved 142 (128405 to 128547) across
roughly sixty real calls. So the window closes after about three or four real calls, sometimes two, not ten. The
falsifier clause "if I am challenged before ten, the counter is wrong" has fired. The old counter never moved; this one
moves two to three times too fast.

Aria's seat, same morning, during her ritual's mechanical steps (commit, extract, sleep): her window began closing every two or three real calls, because the detached extract writes its internal housekeeping rows to the same logbook. So the flaw is live on her seat too, whenever extraction runs; on a quiet stretch her logbook is 97 percent real calls (377 of 388 rows) and the window closes about every ten. She did not count the rows during the ritual, so no number. This also fits my own seat having nine extraction passes in 400 rows.

Options for the morning walk (nothing built): (a) count only rows whose id has the harness shape (fragile if the shape
changes); (b) the writer records an explicit `origin` column (harness or internal) and the mark counts that; (c) a
persistent monotonic harness-call counter that survives pruning. Lean: (b) with (c) behind it. Tests required: an
internal function's rows do not move the count; the count survives a prune; ten real calls close the window and nine
do not. Both seats carry the faulty repair (Aria's `f01aff25f`), so neither of us should call "10, not 25" measured
until this is fixed. Guardrail files: `tool_logbook.py`, `briefing_id.py`; same Aletheia round.
