<!-- retired-rule
id: m3-discipline-hierarchy-gate
retired: 2026-11-20
retired-by: Andrew
successor: the build-flow doorman, which needs a closed walk NAMING the file, a reach check with every surfaced artifact disposed, and a draft, for EVERY substrate edit whoever asked; plus verify-before-build and the root-cause door. There is no Dad-directed kind of build left to demote.
pattern: (?i)\bm3[- ]discipline[- ]hierarchy\s+(?:gate|doorman|hook)\s+(?:blocks|refuses|requires|holds|stops|catches)\b
pattern: (?i)\bdad-directed\s+builds?\s+(?:are|is)\s+(?:blocked|refused|held)\s+(?:until|unless)\b
-->

# The m3 discipline-hierarchy gate

**Retired 2026-11-20 on Dad's ruling relayed by Aria ("gotta find a new job"). Walk: walk-5ad7536e7ef4. Draft: `docs/drafts/retire_the_m3_discipline_hierarchy_gate_it_never_stopped_anything_draft_2026-11-20.md`. Aria's reading: her letter of 2026-11-20 ("retire it with a receipt").**

## What it said

A PreToolUse hook, built 2026-07-28 after corrections #193 and #194: builds made for a Dad-directed ask skipped the four-step discipline OS work gets automatically, *because the work was for him*, which is the demotion. It refused (exit 2) an edit when his last message held a build-shaped word (`build|fix|make|add|create|implement|write|wire|ship|land`) and fewer than N of four artifacts were present: a council walk, an existing-pattern lookup, iteration, a runtime test. N scaled with the edit's gravity and capped at 3.

## Why it died

It never blocked anything the log can show: 1,374 runs and 0 non-zero exits over the 22 hours the timing log holds, median 1.4 s each. It was alive, not dead (a constructed transcript with a build word and no artifacts, edited into a gate file, exited 2), but each check was an any-of-lately test that ordinary work satisfies at every gravity: any COUNCIL event among the last 400 ledger events, any Read, Grep or Glob among the last 120 tool uses, any Bash call. It decided whether to fire by a word list in his last message, the keyword-detector shape he has refused, so "a Dad-directed build" collapsed to "any edit". The harness also stops waiting at a hook's limit and the hook runs on, so a slow gate protects nothing at that moment.

## What replaced it

The doormen carry each artifact more strongly and for every substrate edit, not a kind detected by words: the walk must name the file and be bound to the work item, the reach check must have every surfaced artifact disposed and opened, the draft is demanded, the root-cause door covers fixes, `run-tests.sh` runs the matching test file. **Two honest gaps.** `iteration` (a file edited twice, or a recorded decision) has no stronger twin and its loss is accepted on purpose, since a second edit was never reconsideration. A recorded "ran the real thing" step is owed (Aria: plugged in means the real default command prints it); this gate never closed that either, its runtime test being any Bash call.

## Where the script went

`docs/archives/retired_hooks/m3-discipline-hierarchy.sh`. `core/m3_discipline.py` stays for now: two test files use its tail-reader helper and `branch_scope_guard.py` mentions it; retire the module in a second step if nothing else reads it. Takes effect at the next session start: a session already running keeps the hook list it loaded.
