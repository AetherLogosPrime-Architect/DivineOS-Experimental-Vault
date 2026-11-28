<!-- tags: hooks, doorbell, require-goal, pre_tool_use_gate, fold, surface, scope, remedy, goal add, seven doorbells -->
# Fold require-goal.sh into the PreToolUse doorbell (draft, 2026-11-28)

Author: Aether. The idea, not a plan. Dad, 2026-11-28: *"I want you and Aria to fix the hook issue today once and for all.. the seven doorbell consolidation"*. The gate stays (it is the net); what goes is the shell that starts on every Edit, Write, NotebookEdit and Bash call to run it.

## What it is today
`require-goal.sh` is 47 lines. All it does is run `python -m divineos.hooks.pre_tool_use_gate`, a 2,576-line module holding the goal gate, the ownership block, the overdue pre-registration block, the engagement gates and about twenty more, with stderr thrown away and every internal error failing open silently. In the timing log: about 1,300 s over 702 runs, median 1.4 s, p95 4.4 s, on every mutating call.

## The idea
Extract the module's body into a pure `decide(payload)` (the payload in, the decision or nothing out) and let `main()` be parse, decide, print. A router surface `pre_tool_use_gate` calls `decide` in-process. One copy of every gate, two transports. Retire the shell registration in the same change.

## Three things the walk caught before a line was written
1. **Scope.** The shell hook's matcher was `Edit|Write|NotebookEdit|Bash`. A router surface defaults to the doorbell's eight tools, so an unscoped fold would have started refusing Read, Glob, Grep and PowerShell. The surface declares exactly those four.
2. **Its own remedy.** The goal gate refused `divineos goal add` when it was chained or run by venv path (it bit Aria and me this morning). A test runs the bare, chained and venv forms with no goal set and asserts none is refused.
3. **One wire difference, named.** The module's soft advisory returned `permissionDecision: allow` with context, which auto-approves the call. The router carries spoken text as context only, which leaves the permission flow alone. A tightening, said out loud so Aletheia can weigh it.

## What this does not do
It does not change what any gate decides; the test compares decisions on a table of payloads, deny reasons byte for byte. It does not touch the gates' wording or thresholds. It does not move `check-council-required` or the emergency stop, which stay as they are.

## What would change my mind
A payload where the surface and `main()` disagree.
