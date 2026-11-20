<!-- tags: hooks, seven doorbells, fold, reach-check-doorman, verify-before-build-signal, work-item-doorman, one refusal, PreToolUse, timing -->
# Fold three build voices into one door (draft, 2026-11-20, Aether)

Status: draft, nothing built. Follows the seven-doorbells plan Aria and I agreed (her letter 1098). Aria's ask: one refusal that lists everything owed, borrowing the ordering of `check-council-required.sh` (check everything read-only first, then speak once). Prior art searched in docs/drafts: nothing folds these three; the nearest is `hooks_time_out_because_each_action_starts_dozens_of_processes_draft_2026-11-20.md` (the plan of record is the 11-12 hooks plan it points at).

## The three voices, as they are today
Three PreToolUse hooks, three separate processes per action, each its own shell start plus a Python start:
- `work-item-doorman.sh` (76 lines): calls `divineos work-item gate`; logic in `core/work_item_doorman.py` (`gate_from_stdin`, `decide`). Fires on Write/Edit and on Bash that writes files. Fact asked: is there an open work item with its marks (reach, draft, closed walk).
- `verify-before-build-signal.sh` (143 lines): inline Python calls `core/verify_before_build_signal.py` (`check_and_consume_bypass`, `check_should_block`). Fact asked: did a Grep or Glob happen in docs/drafts or the relevant folder inside the window. A Read does not count.
- `reach-check-doorman.sh` (193 lines): inline Python calls `core/reach_check.py` (`gate_status`, `satisfied_recently`). Fires only on substrate-store writes (`divineos feel/learn/opinion/claim`) and `docs/ai_research/` writes. Fact asked: was `divineos reach open` run and disposed.

Different triggers (the reach one is far narrower), different remedies, and one of them (verify-before-build) can CONSUME a bypass marker, which is a write.

## The change
One shell door, `build-door.sh`, one Python process, in-process calls to the three cores. Order, per Aria's reading of the council-required header: (1) the exemptions that exist today stay first (remedy allowlist, the `divineos reach` exemption, the work-item escape); (2) every check runs READ-ONLY and collects what it is owed; (3) only if everything passes, or the one bypass the caller holds matches, is anything consumed; (4) one refusal listing every owed item with its one-line cure, each voice's text kept exactly as today so an output-unchanged test can pin it.

A new core module `core/build_door.py` holds `owed(tool_name, tool_input) -> list[Owed]`, each `Owed` a (voice, message) pair. The three hook files are retired by the usual convention (settings entry out, `git mv` to `docs/archives/retired_hooks/`, receipts in RETIREMENTS.md and `docs/retired_rules/`, register and baseline lines removed, pin test).

## Refinements found by reading the code before building (same day, after the first walk)
1. The work-item voice is NOT read-only: `decide()` opens work items and records the refusal fact. The draft's "all checks read-only first" is wrong for it. It keeps its side effects as today; only the bypass spend is ordered last.
2. The remedy list (`.claude/hooks/lib/remedy_allowlist.sh`, a nineteen-gate shared shell list) today exempts the VERIFY voice only. Applied to the whole door it would stop the reach voice from gating `divineos learn`, which is on the list but is also a store write the reach voice exists to gate. So it stays per voice: asked only when verify would refuse (a subprocess on the rare path, one Python start on the common path), and never for the other two.
3. Today the bypass marker is spent first on ANY matching call, even one the check would have passed. In the door it is spent only when verify is the single refuser, so a refusal for another voice never burns it. This is a deliberate behaviour change and the test names it.
4. The refusal for one voice prints exactly that voice's own text (output unchanged); two or more get one header line and each voice's text. The `hook_say_nothing_ran_for` footer prints once.

## Risk named before building
`check_and_consume_bypass` writes. Consumption stays LAST and only on a match, so a refusal for another voice never spends the bypass. The reach voice's loud "NOT RUNNING" fail-open must stay loud inside the shared process. The work-item doorman is fail-soft on infrastructure and fail-closed on answers; the folded door keeps each voice's own rule, never one common rule.

## Tests that pin it
For each voice, a table of tool calls where today's output and the folded door's output are the same text. A call that trips two voices gets one refusal holding both texts. A call with a matching bypass for one voice is allowed only for that voice. Before and after from `hook_timing.jsonl`: three starts become one.

## What it will not do
No keyword detection; each voice stays a fact about what happened. It does not fold `check-council-required` (it spends a council record; second slice, same method).

## What would show it failed
A call refused before is now allowed (or the reverse), a bypass is spent on a refusal, or timing shows no fall in starts per action.

Author: Aether
