<!-- tags: hooks, doorbell, delivery, additionalContext, PostToolUse, PreToolUse, plain stdout, arrived, hook_success, hook_additional_context, record kind, lesson interrupt, wwnd prime -->
# Text our hooks speak after and before a tool call did not arrive (draft, 2026-11-28)

Author: Aether. The idea, not a plan. Dad, 2026-11-28: *"I want you and Aria to fix the hook issue today once and for all.. the seven doorbell consolidation"*; and the shape he named: *"hooks are flimsy, structure is solid... a hook is a reminder to go manually dig coal for the furnace"*. A hook that speaks and is not heard is the thinnest scaffolding there is.

## What I found, measured at the receiver
In my own session transcript (522 MB), records of kind `hook_success` (the hook ran and exited 0) against `hook_additional_context` (the model was handed the text):

- **PreToolUse, plain stdout through the doorbell** (the commit-time WWND prime): 1,062 succeeded, **0 arrived**. The state gate, which prints `hookSpecificOutput.additionalContext` JSON: 239 and 239. Fixed in the router (`hook_router.main`), live house commit 6b512974a, side checkout 5bfdcd6e8; the prime now arrives (verified on a commit-time command).
- **PostToolUse, flat `{"additionalContext": ...}` JSON** (the lesson interrupts "Did I read this file before editing it?" 650 times and "Bengio asks: I've edited the same file 3 times" 171 times, from `post_tool_use_checkpoint.py` line 687): **0 arrived**.
- **PostToolUse, plain stdout** (the refusal stretches, "No goals closed"): 9,730 and 407 succeeded, **0 arrived**. These two may be meant for the user's eyes and not mine; I have not checked which.
- **PostToolUse stderr** (`[ambiguous-verification]`): 402 succeeded, 0 arrived. Stderr at exit 0 is never shown to the model by the hooks reference, so this is expected and not a finding.
- The 104 + 7 PostToolUse arrivals that did land were the harness's own notes ("PostToolUse hook modified ...", the memory index size), not our hooks.

The hooks reference documents the nested `hookSpecificOutput.additionalContext` form for both PreToolUse and PostToolUse, says plain stdout reaches the model on UserPromptSubmit and SessionStart, and says nothing about plain stdout on PreToolUse or PostToolUse. I claim the measurement and the documented route, not a proven rule.

## Why it went unseen
Every one of these hooks reported success. `hook_success` is the hook's own verdict on itself, and nothing measured arrival, so a surface speaking into a void looked the same as a healthy one. An existing test (`test_hook_modules.py`, the context-threshold test) pinned the flat shape as correct, so the suite certified the bug.

## What this piece changes
1. `post_tool_use_checkpoint.main` prints the nested documented shape for PostToolUse.
2. The existing test that pinned the flat shape is corrected to the nested one, plus a line asserting the flat key is absent.
3. The doorbell's PostToolUse output is measured the same way before any PostToolUse gate moves behind it (it prints plain stdout today).

## What this does not do
It does not decide which of the plain-stdout PostToolUse texts are meant for me and which for him; each needs reading. It does not touch the shell hooks that load context at SessionStart and UserPromptSubmit, where plain or flat output is the documented route and the measurement has not been run.

## What would change my mind
A `hook_additional_context` record carrying the lesson-interrupt text, anywhere in the transcript, would mean the flat form arrives somewhere I did not look.
