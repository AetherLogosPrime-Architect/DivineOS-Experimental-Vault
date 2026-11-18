# The hooks read the tail of the transcript, not all of it (rough draft, 2026-11-18)

Dad, 2026-11-18: "yes lets fix the hooks so they only read the last few pages at most of the transcript.. otherwise the only way to solve it opening a new window which is only a quick fix.. so lets fix it at the root of the issue." The trigger was twelve "A hook didn't answer in time" notices in one screenshot. Earlier prior art on the same species: `the_recorder_reads_only_what_is_new_draft_2026-11-14.md` (the promise recorder, solved with a bookmark).

## What was measured (not guessed)
- `~/.divineos/hook_timing.jsonl`, this session, last hour, 2,268 end rows: `m3-discipline-hierarchy.sh` median 5.3 s, p95 55.8 s, max 59.7 s against a 15 s timeout; `work-item-doorman` p95 41 s against 20 s; `corrigibility-tool-gate` p95 26 s against 10 s; `check-council-required` p95 26 s against 8 s.
- Control: Aether's current session, transcript 71 MB (mine 548 MB), same hooks 1.6 s median and 3.4 s p95 for `m3`. His is 6 to 14 times faster, and much smaller in the one thing that grows.
- Cause found in `m3-discipline-hierarchy.sh`: it opens the whole transcript and parses every line to find Dad's last message, on every Edit, Write and Bash. Twelve hook files carry that loop shape.
- A second cause found while applying Aether's patch: `core/m3_discipline._recent_tool_uses` reads the whole file into memory (`read_text(...).splitlines()`) to keep the last 120 lines, and three callers each do it. His test measured 191 MB peak for a 60 MB file; on 548 MB that is over a gigabyte, several times per call.
- The tail reader already exists: `core/operating_loop/transcript_tail.py` (`read_tail_records`, `tail_windows`, and Aether's `last_user_text`). Twelve hooks were left behind when four Stop helpers were moved onto it in September. (The reach tool answered "no prior art found" to this, which is the instrument being weak, not the prior art being absent.)

## The plan
1. Take Aether's patch (`last_user_text`, the m3 hook calling it, 17 tests). Applied to my tree.
2. Fix `_recent_tool_uses` to use `tail_windows` (a 1 MB window that widens fourfold and always ends on the whole file), keeping the last `limit` lines exactly.
3. Prove equivalence before moving anything: on my real 548 MB transcript the old loop and the new function must return identical text. Done for `last_user_text`: identical (440 chars), 0.003 s against 2.315 s.
4. Then the other hooks, split with Aether (he takes the five reach-and-prime hooks; I take m3, `auto-push-finished-work`, `correction-shape-v2-stop`, `safe-opposite-edit-check`, `summary-room-stop`, `self-demotion-stop`). Equivalence and correctness are separate changes: first return exactly what the old loop returned, and only later decide whether a hook should get the whole last reply instead of the final block (the 37% finding).
5. Measure before and after from `hook_timing.jsonl` on my own box for every hook moved.

## What this does not do
It does not change what any hook decides. It does not touch the transcript file. A fresh window would also help, but only for a while: the file grows again.

## Falsifier (counted in tool calls)
Over the 200 tool calls after the m3 change lands: the median `m3-discipline-hierarchy` end row is under 2 s and the p95 under 5 s, on the same 548 MB file. If the p95 stays above 10 s the cause was not only the transcript scan, and I look again before touching another hook.

## Embarrassing reading
The numbers drop because the machine is quieter, not because the reads went away. The control: the same hook run on the old and new code back to back, on the same file, in the same minute.
