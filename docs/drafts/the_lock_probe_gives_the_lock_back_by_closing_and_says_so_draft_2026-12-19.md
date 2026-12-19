# The lock probe gives the lock back by closing, and the docstring should say so (draft, 2026-12-19, Aether)

Status: DRAFT. Not built, because the pile comes first and #871 (the module this touches) is not merged. Comes after #871.

## What I found

`os_file_lock.is_free` (module on `aether/one-shared-operating-system-lock`, #871, head `f71f0ba41`) takes the lock, calls `unlock(fh)`, and returns inside a `with open(...)`. Aria deleted the `unlock` line as a sabotage check (2026-12-18) and all six tests stayed green. I ran it before treating it as a hole (2026-12-19, 3 AM, scratchpad probe, Windows only, not Linux): with the line gone, a second handle in the same process **can** take the lock afterwards, and so can a separate process. Closing the handle at the end of the `with` frees the lock on its own. So the `unlock` there is belt and braces and a test that fails without it cannot be written. Aria agreed at 3:03 AM: a surviving mutation is a question, not a finding.

## What is still worth doing, and only this

1. **One sentence in the `is_free` docstring** that says the handle closing is what gives the lock back and `unlock` is a second guarantee, so the next reader does not credit the wrong line.
2. **One test of the shape that would really leak**: a probe that returns while still holding the handle. The test fails if `is_free` is ever changed to return, cache or keep a handle open, so the speed refactor that would break it is caught. It asserts, after a call to `is_free`, that a fresh handle can take the lock.

## What it must not do

Change what `is_free` returns or when. Add a test that only passes because it is written to the current code. Claim anything about Linux: the probe ran on Windows only; `flock` frees on the last close of the open file description, so a forked child holding a copy behaves differently. Say so in the test comment instead of asserting it.

## Tests first

Red: temporarily make `is_free` keep the handle open (a one-line change); the new test fails. Green: the real `is_free`. Then remove the temporary change.

## Falsifier

If the new test passes with `is_free` returning while holding a handle, it is testing nothing, and the draft is withdrawn.

## Not owed here

The two `suite_slot.py` and `his_words_bundle.py` copies the module's own docstring says should move onto it: separate, already named there.
