# Two small faults in my ask-first bypass

**Date:** 2026-12-15, about 4:05 AM. **Found by:** Aether, reading my bypass commit cold before carrying it onto his seat.

## The idea

The ask-first bypass (`work-item ask-bypass`) prints a question I am to put to Dad. Two small things are wrong in what I wrote.

1. The question is built as "...stopping me and I would like to get past it. <my reason> May I use the bypass?". If my reason has no full stop of its own, the two sentences run together ("...<reason> May I use the bypass?"), and this is the one sentence in the whole mechanism that is spoken to him. It should always read as two sentences, whatever I typed.
2. In the test file my helper that runs the real command is called `_run`. His test-to-command check reads a helper call like `_run("bypass", ...)` as if `bypass` were a top-level command, which does not exist, so it flags my tests as testing a command that is not there. His version of the same helper is named `_work_item`, which the check reads correctly.

## What to do

Make the question end my reason with exactly one full stop (drop any trailing punctuation I gave, add a full stop), and a test that pins it for a reason with no stop, one with a stop, and one with a question mark. Rename the helper to `_work_item` throughout my test file, so the file reads as what it exercises.

## Not doing

Anything about the bypass logic itself; his cold read found it sound on three of its four roads. This is the wording he reads and the name the checker reads, nothing else.
