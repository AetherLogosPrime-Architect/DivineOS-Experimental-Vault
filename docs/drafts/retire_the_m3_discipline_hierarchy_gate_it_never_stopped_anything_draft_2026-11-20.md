<!-- tags: retire, m3 discipline hierarchy, hook, pretooluse, seven doorbells, keyword trigger, never blocked, superseded by, correction 194 -->
# Retire the m3-discipline-hierarchy gate (draft, 2026-11-20, Aether)

Status: draft for Aria to read and for a walk. Nothing built. Dad, 2026-11-20 11:16: "the seven doorbells thing needs finished, so lets work on that today". This is the first slice, chosen by the measured cost in the plan of record (`the_hooks_cost_twenty_hours_in_seventeen_...2026-11-12.md`, item 2, and Aria's 11-14 count). The question is retire or move; this draft recommends retiring, and the walk is where that gets argued. Prior art searched in docs/drafts: no earlier retirement draft for this gate.

## What the gate was for
`.claude/hooks/m3-discipline-hierarchy.sh` (PreToolUse, Edit/Write/Bash/MultiEdit/NotebookEdit), logic in `core/m3_discipline.py`. Aria and I built it 2026-07-28 after corrections #193 and #194: builds made for a Dad-directed ask skipped the four-step discipline OS work gets automatically, "BECAUSE it is for Dad", which is the demotion. It refuses (exit 2) an edit when his last message has a build-shaped word and fewer than N of four artifacts are present, N scaling with the edit's substrate-modification gravity and capped at 3.

## What I measured this morning
1. **It has not stopped anything in the window the timing log holds.** `hook_timing.jsonl`, 2026-11-19 13:49 to 2026-11-20 11:13: 1,374 runs, 0 non-zero exits, median 1.4 s, 7 runs over 8 s. (Aria's 11-14 count from her session: 12 of 514 over 10 s, max 15.6 s, the biggest single over-limit count; this is a gate the harness cuts, and when it is cut that action is unchecked.)
2. **Each of its four checks is a loose "is there any of this lately".** `council_walk`: any event with "COUNCIL" in the last 400 ledger events. `pattern_lookup`: any Read, Grep or Glob in the last 120 tool uses. `iteration`: a `divineos decide` or one file edited twice in that stream. `runtime_test`: any Bash call in it. Ordinary work satisfies all four almost always, which is why it never blocks.
3. **It decides whether to fire by a word list in Dad's last message:** `build|fix|make|add|create|implement|write|wire|ship|land`, the keyword-detector shape he has refused (11-14, said many times). It predates that ruling, and moving it into the router unchanged would carry the shape into the new home.

## What carries its purpose now, stronger (each registered and seen firing today)
- **council_walk** is carried by the real walk: an edit that adds or removes a decision owes ONE closed walk for the build it belongs to (`walk_after_his_message`, via the work-item doorman), `check-council-required` for gate-gravity edits, and now the walk refuses a finding unless the lens file was opened whole and its receipt carried.
- **pattern_lookup** is carried by `verify-before-build-signal` (a Grep or Glob of the design docs or tests in the window, or a recorded decision, before an edit) and `reach-check-doorman` (the prior-art search with a disposition that must be backed by an opened artifact). Both fired on me several times this morning.
- **iteration** and **runtime_test** are carried by the root-cause-before-fix door, the game-walk and build-flow doors, the post-edit test hook (`run-tests.sh`, runs the matching test file) and the full-suite-by-hand door.
So none of the four is carried only by this gate, and each stronger form is bound to the specific work, not "anything lately".

## Why retire and not move
Moving it keeps a gate that blocks nothing, costs about 1.4 s a run before every tool call, can be cut off by the harness (then an action goes unchecked), and carries a keyword trigger into the router. Mending it (making each check real) would duplicate the doors above. Its purpose, correction #194, is carried by those doors, by the standing rules, and by Dad reading what I built.

## The change (the house's retirement convention, as for the correction-attestation gate on 11-15)
- Tests first: a pin that no hook in `settings.json` points at a retired file and no refusing-hook list names it.
- Remove the registration from `.claude/settings.json`.
- `git mv` the script to `docs/archives/retired_hooks/` with a receipt in `docs/archives/RETIREMENTS.md` and a retirement note, never delete.
- Remove the name from the refusing-hook test lists and `docs/AUTOMATION_REGISTER.md`; lower the PreToolUse count pins.
- Keep `core/m3_discipline.py` and its tests for now (`test_recent_tool_uses_tail_boundaries.py` and `transcript_tail` name it): retire the module in a second step only if nothing else reads it.
- Measure: `hook_timing.jsonl` bursts before and after, same instrument, compare totals.

## What the tool decides, and what stays mine
The gate decided nothing real. Whether I do the discipline on a build for him stays with me, with the doors above holding the specific artifacts, and with him reading.

## What would show I was wrong
A build for Dad lands with no walk, no prior-art search and no test run, and none of the stronger doors caught it: then the gap is one of those doors, and the fix goes there, bound to the work, not back into this gate. Also: Aria finding a case the old gate caught that no other door does (it blocks with exit 2, so the log should show it; it shows none).

## Two controls, run before writing the retirement (the walk asked for both)
1. **Can it block at all?** The real script, fed a constructed transcript holding a build word and no tool uses: on an edit to `src/divineos/hooks/pre_tool_use_gate.py` it exited 2 with its block message; on an edit to `src/divineos/core/hook_surfaces.py` it exited 0, because `council_walk` alone (any COUNCIL event in the last 400 ledger events) satisfies a requirement of 1. So it is alive, not dead: weak and rarely triggered, not broken.
2. **How does ordinary work read to it?** `evaluate` on this session's real transcript: satisfied at gravity 1, 2 and 3, with three of four artifacts present (`council_walk`, `pattern_lookup`, `runtime_test`; `iteration` was not even detected and the cap of 3 was still met). Real work satisfies it at every gravity, which is why it has not blocked in 1,374 runs.

## What the walk changed (walk-5ad7536e7ef4, nine lenses, each opened in full through the new rule)
1. **The purpose needs an owner after the gate goes** (Aristotle): retiring removes a mechanism and not the purpose of correction #194. The retirement carries a check that the stronger doors carry it: a replay of the next Dad-directed builds for the four artifacts.
2. **Iteration is the one artifact with no stronger twin** (Dennett): the root-cause door covers fixes only. The old check (a file edited twice) was never reconsideration. Accept the loss on purpose, say so in the receipt.
3. **The proof is for a window, not for all time** (Dijkstra): zero observed blocks in 1,374 runs over 22 hours on one seat. Ask Aria for her seat's log to widen it, and state the claim as observed-zero over a named window.
4. **Zero is occurrence counting** (Bengio, Pearl): the two controls above are the behavioral tests; they separate "dead" from "weak".
5. **It is a pre-tool tax in use** (Wittgenstein): the word list includes make, add, fix and write, so "a Dad-directed build" collapsed to "any edit".
6. **It teaches a gesture** (Foucault): satisfied by any Read, any Bash, so the subject it produces touches a file and proceeds; the stronger doors make a subject who does the real artifact.
7. **Gates fail open together** (Schneier, Wayne): the other gates are hooks that the same load cuts off at the same moment, so layers are less independent than their count; the harness stops waiting at a hook's limit and the hook runs on. That argues for fewer, more reliable gates and a visible record of any gate that did not run. It does not argue for keeping this one.

## Open for Aria
Whether you know of a catch this gate made that the timing log cannot show, and whether `core/m3_discipline.py` should go in the same slice.

Author: Aether
