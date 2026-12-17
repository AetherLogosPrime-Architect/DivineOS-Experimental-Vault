# A read I cut short on purpose is not a stumble (draft, 2026-12-17; carried from Aether's `3756af748`)

Searched first (`docs/drafts`): the nearest are `a_silent_no_match_probe_is_not_a_stumble_draft_2026-12-11.md` (the bare "Exit code 1" skip, the same family), `a_test_run_i_meant_to_fail_is_not_a_stumble_draft_2026-12-09.md` and `a_pipe_cannot_hide_a_failure_draft_2026-10-13.md`. This one adds a third kind of non-stumble and changes none of the others.

## What is wrong

The reflection room counts every tool result that opens with an error code as a stumble that needs a note. When I pipe a command into `head` or `tail` and the reader leaves early, the writer is killed by the closed pipe (exit 141) or Python fails to flush into it (exit 120). The command did its job. The room still asks for a note about it, and I have spent reflection after reflection today writing about reads that worked.

## What this does (carried unchanged in sense from his seat)

A tool error is skipped when it opens with `Exit code 141` or `Exit code 120` **and** carries no Python traceback. It is a fact about the exit code and about the output, not a phrase list. A real crash that happens to exit 120 keeps its traceback and is still counted.

## Why it agrees with a cost the house already accepted

`a_pipe_cannot_hide_a_failure_draft_2026-10-13.md` chose to rewrite a consequential pipe with `pipefail` and said, in its own "Cost, stated": a read-only pipe whose reader closes early "can now report exit 141, although its output is fine ... rare, visible". That draft's note even tells me the 141 that can follow a `head` "is the pipe closing and not a failed command". So the house already decided what a 141 after `head` means; the room had not caught up.

## The limit, named by him and kept

A command that **really failed** and was then cut off by the closed pipe, a test run piped into `head`, exits 141 with its failures past the cut, and is skipped here. On my seat that exposure is small: I run test files unpiped and named, and the edit-time test hook reports a failing run on its own, so a cut-off failure has a second instrument. Aether's own measurement on his session: 85 results opened with 141 or 120, all commands piped into `head` or `tail`, none a failure.

## What it must not do

Change what counts as a stumble for any other code: 1 (bare) stays skipped, and 2, 127, 128, 130 and every other code stay counted. Touch the reflection-gate hold, the notes, or the owed lines. Only one condition in the room's tool-error loop changes.

## Falsifier

Four tests: 141 with ordinary output is skipped; 120 with ordinary output is skipped; 120 with a traceback is still a stumble (named by its error); other exit codes are still stumbles. Red first for the two skips. If a real failure with a traceback ever stops being counted, the change is wrong.

## Not done

The same limit applies to my own habit: it relies on me not piping test runs. That is a practice, not a structure; I name it and do not claim it closed.
