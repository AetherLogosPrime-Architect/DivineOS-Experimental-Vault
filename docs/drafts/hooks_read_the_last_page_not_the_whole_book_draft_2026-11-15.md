# Hooks read the last page, not the whole book (draft, 2026-11-15, Aether)

Dad, 2026-11-15 10:39 PM: "i just want the hook problem solved right now as its been put off for too long and now its causing slowdowns so it needs fixed". Aria measured the cause under the cancels (her letter 2026-11-15, "a stop hook reads my whole transcript and peaks at 4 gigabytes"): about ten hook scripts open the whole transcript every time they run; on her 463 MB file one run peaked at 4.19 GB, about nine times the file size.

## What I measured on my seat, tonight (not recalled)
- Transcript: 221 MB, 101,845 lines.
- `m3-discipline-hierarchy.sh` (PreToolUse, fires on every Edit, Write and Bash) scans the WHOLE file line by line to find the last user message: 1.4 s on a quiet machine, growing with the file. Then, because its build-verb test matches ordinary words (build, fix, make, add, write, ship, land), it very often reaches `core/m3_discipline.evaluate`, which calls `_recent_tool_uses` THREE times (once per signal), and each call does `p.read_text().splitlines()` on the whole file and keeps only the last `TRANSCRIPT_LOOKBACK_ENTRIES` lines. Three whole-file reads into memory per tool call, to look at the tail.
- So the fix is not a rewrite of the doorman. It is the same function the doorman already has, reading the last page.

## The change (slice 3 of my half)
- New `src/divineos/core/transcript_tail.py`: `last_lines(path, count)` (reads backward in blocks, splits on bytes at newlines so a multibyte character cannot be cut, never holds more than the tail) and `last_user_text(path)` (walks backward and returns the text the old forward scan would have ended on, including the quirk that a string-valued content counts even when empty).
- `m3_discipline._recent_tool_uses` uses `last_lines`. Same output, tail cost.
- The hook's last-user scan uses `last_user_text`. Same output, tail cost.
- The hook stays a shell hook for now (it refuses, so moving it behind the router has a higher bar and is the next slice); this slice makes it cheap first. The same helper is then available to the other nine whole-reads (Aria takes `lepos-channel-reflect.sh` and the Stop ones).

## Tests first
Equality with the old behaviour on awkward files (empty, one line, no final newline, a line longer than the block, multibyte characters at the block edge, count larger than the file, the last user message buried under thousands of tool results), AND a cost test: on a 60 MB synthetic file the peak extra memory is a few MB and `read_text` is never called.

## What the tool decides, and what stays mine
Nothing is decided here; this only changes how much of the file is read to answer the same question. Whether a build had the four disciplines stays with the doorman and with me.

## What to expect when a hook is retired while a session is running (found 2026-11-15 11:05 PM, Dad asked)
A running session keeps the hook list it loaded at its start. When I archive a hook's file and remove its registration, that session still tries to run it, the wrapper finds the file missing, prints "NOT RUNNING, file missing" and exits 127, and the harness shows "a hook gave no usable answer, so it didn't check this action." Proven from the transcript: four exit-127 records in `PreToolUse` on Read and Edit, 86 to 199 ms each (a missing file, not a timeout), on the matcher that only `pre-tool-context.sh` had. It is expected, harmless (the work moved into the doorbell, which loads current code on every call), and gone at the next session start. Not a bug to fix, but the retirement receipt should say it so nobody reads it as a new fault.

## Slice 6 (2026-11-16, daytime, after his "proceed"): a declared exception in the router, so his-voice can move without being weakened
`his-voice-ends-the-turn.sh` is a PreToolUse doorman on every tool (matcher `*`) that holds me still when he speaks mid-work. Moving it behind the doorbell as a surface would apply the router's remedy downgrade (`is_remedy` on the Bash command): a prescribed-remedy command would pass while he is speaking, which the shell hook deliberately never allowed. So the router needs one small, declared thing first: `SurfaceOutcome.remedy_proof` (default False: every existing gate unchanged; True: this refusal stands in front of a remedy and the router says why it does not stand aside). Tests first: `tests/test_a_refusal_can_decline_the_remedy_exemption.py`. Then, as the next slice, his-voice moves with its existing tests repointed and the refusing case run end to end through the doorbell. Not a keyword anything: the flag is a declaration on the outcome and the decision stays with the module that already decides whether he spoke.

## Falsifier
The tail result differs from the whole-file result on any fixture; or after the change a hook run on the real transcript is not measurably cheaper in peak memory and time on the same file (I will read both numbers before and after, and say if it is not).

Author: Aether
