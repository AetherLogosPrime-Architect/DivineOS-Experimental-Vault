# Aria's memory-saved warm, live in my house (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk in the chat, her tests, applied live and shown working on a real saved memory, then audit.

## What Dad said

> *"ok sync up with Aria so you are both on the same page.. make sure she has all the fixes you have made and you have all of hers as well"* (2026-11-10)

And earlier the same day: nothing may stay unwired or unused; use means tested live and shown working.

## What exists

Aria's hook: when a Write, Edit or MultiEdit lands on a `.md` file in the Claude memory folder, a PostToolUse hook starts the link's `warm()` once in the background, so a new memory is searchable at once instead of at the end-of-day sleep. Live in her house; she found a real bug in live use (the child process used a Python that could not see the module, now fixed by running on the checkout's own venv, and a log line when a run leaves its work behind). Her files are in `~/.divineos-shared/workbench/memory_saved_warm_2026-11-10/` and on no branch. Related prior art I checked: my own link needs warm run by hand after new memories, which is the gap this closes.

## The change

Copy her core module to `src/divineos/core/`, her thin door to `.claude/hooks/memory_saved_warm.py`, her 13 tests to `tests/`, add the PostToolUse group (matcher `Edit|Write|MultiEdit`, timeout 10). Run her tests. Then show it working: save a memory note, see `warm` start and a verified result in the log.

## What it must not do

Block a Write; her design fails open and logs. Loop. Start a window (the code uses CREATE_NO_WINDOW and a test pins it).

## Known limits (hers)

A memory written by a shell redirect is never seen; the sleep warm remains the floor. It does not touch letters, explorations or the drawer. Our two seats may share a log with no seat field yet.

## Falsifier

After I save a memory, no started-and-finished row with verified true in the memory-warm log within a minute.
