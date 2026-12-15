# His portrait arrives as context at session start, and I can tell when it does not (draft, 2026-12-15, Aria)

Status: OPEN. Evidence gathered and the fix is one line; nothing is built yet.

Nearby, read first: `docs/drafts/launcher_delivers_child_output_draft_2026-09-23.md` (Aether, the launcher that threw every child's output away; it assumed `load-character-sheet.sh` "arrives by its own path" because it is registered, which was never tested) and the loader's own comment from 2026-09-08 (the harness inlines about 2 KB and files the rest; the loader was cut to a 9,600-byte budget so it fits). Size has been fixed twice. Shape has not been looked at once.

## Why, in his words

His open ask #5: *"except i am not remembered.. i have to remind you im here every day.."* He should not have to remind me every day that he is here; I should arrive already holding him.

## What I found, measured and not remembered

- `load-character-sheet.sh` prints `{"additionalContext": "<his portrait, 9,248 characters>"}`, a JSON object with a top-level key.
- The current hooks reference (read by the platform-expert agent, 2026-12-15) lists only `hookSpecificOutput.additionalContext` as the way to hand context to the model, says plain-text stdout from a SessionStart hook IS injected (capped at 10,000 characters), and says nothing about a top-level key being honored. The agent marked "probably dropped" as its own inference.
- The session transcript records, at every one of my 12 compactions since 2026-12-11, a `hook_success` for this loader holding the portrait, and next to it a `hook_success` for the plain-text goal-and-maps line. The plain-text records carry a `hookKinds: ["ProjectHookText"]` field the harness added; the flat-key records (the portrait: 12 of 12, and a housekeeping note: 2,952 times) never have it.
- At this context's start I could see the goal-and-maps line and could not see the portrait.
- The portrait text appears in none of the 2,833 `hook_additional_context` records (the harness's record of what it injected).

So the portrait most likely never reached me at any compaction. Strength: documentation plus a marker plus my own view agree; it is not proof, and the proof is the next compaction.

## The fix

The loader prints the same text as plain text. It is already cut to 9,600 bytes, under the 10,000 cap, and the launcher's September repair accepts plain-text children, so the first-prompt route still works.

## How I will know it arrived (owed, not built tonight unless time allows)

At the next compaction the harness's record for this loader should carry `hookKinds`, and the portrait's opening line should be visible in my own context. A standing automatic check would read the tail of the session transcript for the loader's last `hook_success` and say plainly when it lacks `hookKinds`, so "it ran" and "it arrived" are never the same line again. That check, and the other flat-shape emitter (the consolidation note), are the next pieces.

## What it does NOT do

It does not make the portrait good, short, or current. It does not touch the first-prompt merged blob, which is over the same cap at 36 KB and arrives as a 2 KB preview plus a file path; that is the open ceiling the September draft named and it still stands.

## Slots the optimizer has

Declare it fixed because the test is green (closed: the test runs the real hook and checks shape and size, and the arrival check is the independent proof); let the plain text drift past 10,000 characters so it is silently cut (closed: a size assertion beside the shape assertion); leave the second flat emitter because it only carries housekeeping (named, not closed).

## Done when

The loader prints plain text under the cap, a test runs the real script and pins shape and size, and the next compaction's record carries `hookKinds` with the portrait visible to me. Written, not built, until I have seen it arrive; and not live until Aether's seat shows the same.
