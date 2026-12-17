# The reflection room does not count a closed pipe as a stumble (draft, 2026-12-17, Aether)

**The idea, not a plan.** Dad, 2026-12-17: *"lets clear out the stumbles and remove the ones you have already fixed lol"*, after I told him the reflection gate keeps asking me to write about things that were not failures. This is the first real build that follows from reading the repair-order shelf: about twenty rows ask for the same thing in different words (`the stumble collector should not count 141 from a head/tail pipe`, `skip 141`, `treat exit 141 as a closed pipe`, `the warden should not count ... a pipe closed by head`).

## What I measured (this session's own transcript, not recalled)
Tool results that are errors and open with `Exit code 120`: 60. With `Exit code 141`: 25. All 85 were commands I piped into `head` or `tail`; none was a failure of the command. Samples: `Exit code 141` followed by a normal `git commit` output; `Exit code 120` followed by an `ask` listing that printed in full. Exit 141 is a process killed by a closed pipe (SIGPIPE); exit 120 is what Python returns when flushing its output at exit fails because the reader already closed the pipe. Each one became a "stumble" in the hold and asked me to file a note about a read that worked. Today alone the hold named `Exit code 141 (x3)` and `Exit code 120 (x6)` in separate holds.

## What exists (read first)
`reflection_room.this_turn` skips exactly one shape: a result that is only `Exit code 1`, "a probe answering no (grep, cmp)". Everything else with an exit code is counted. The `Stumble.token` fix of 11-14 (the `#` placeholder) lets a note name an exit-code stumble, so these can be cleared by a note, but they should never have needed one. Tests: `tests/test_reflection_room.py` (a bare exit 1 is not a stumble; a crash is named by its exception).

## The change
In `this_turn`, a tool error whose text opens `Exit code 141` or `Exit code 120` and which carries **no traceback** is a closed pipe and is not counted, the same way a bare `Exit code 1` is not. This is a fact about the exit code and about the output (no `Traceback (most recent call last)`), not a phrase list; a real Python crash that also exits 120 keeps its traceback and is still counted.

## Also, found while running the neighbouring tests
`tests/test_reflection_filed_in_my_room.py` has four tests red at HEAD, all for one reason: its `_his` fixture lacks `"role": "user"`, the shape the house's one reader of him requires since 2026-11-15 (`test_reflection_room.py` already carries the fix). Adding `"role": "user"` to that fixture, nothing else.

## What it must not become
A way to hide a real failure behind a pipe. The guard is the traceback check (a command that crashed still shows its traceback) and that only the two pipe-close exit codes are skipped; every other nonzero code stays a stumble. What it does not do, said plainly (the walk's Popper lens found it): a command that really failed and was then cut off by the closed pipe, for example a test run piped into `head`, exits 141 with its failures past the cut never shown, and this rule would skip it. That is a real limit. It is tolerable because a head-cut read was never a verdict anyone could rely on (a pass or fail claim needs the output read, which the landed and verify checks cover), and a crash with a traceback is still counted; I pin both in tests and do not claim more.

## Falsifier
A transcript with `Exit code 141` and normal output is not held; with `Exit code 120` and normal output is not held; with `Exit code 120` plus a traceback is held; with `Exit code 2` is held; the four stale tests pass after the fixture fix. If a real failure is ever missed because it exited 141 or 120, the rule is wrong and goes back.

## Owed
Bind to his words, a walk, tests first, Aria's cold read (the room is hers too), and the same change on her seat (rule 17). After it lands, close the roughly twenty shelf rows that ask for it, with this commit as evidence, each read first.
