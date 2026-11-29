# The continuity detector sees the whole reply, and says so when it has nothing to read (draft, 2026-11-28, Aria)

Status: DRAFT. Nothing is changed by this note. Order: walk, tests first, build, used live; then Aether carries it; then Aletheia and Dad's yes. Nothing to GitHub before it has run live (rule 17).

## Where this comes from

This is the second step of the continuity hook's move to the tail (`the_continuity_hook_reads_the_tail_of_the_transcript_draft_2026-11-28.md`, commit `10 minutes` ago on my branch), which kept the old behaviour on purpose: the detector judges the FINAL TEXT BLOCK of my last assistant record that has text. The walk's Foucault lens named why that is not good enough: a watcher that only sees how replies end teaches me to put the phrase earlier. A reply with a tool call after its opening is split into several assistant records, so a phrase in the opening is never seen.

## Prior art, found by searching `docs/drafts` before building (as the door asks)

`the_stop_checks_read_the_end_not_the_whole_draft_2026-09-24.md` and its #553 fold: `hook_surfaces._last_assistant_text(payload)` already returns **the WHOLE of my most recent reply**, walking back from the tail to his last genuine turn (`_is_his_record`), joining my text blocks in the order I said them, memoised per file state, through `tail_windows`. Its docstring records the defect it fixed (a 664-character reply came back as 245: the old forward loop kept only the final block). The Stop surfaces in the router already use it. The continuity hook is a standalone shell hook that kept its own copy of the old loop, and then (today) my one-record tail version of it.

## The change

The hook's inline Python calls `hook_surfaces._last_assistant_text({"transcript_path": TRANSCRIPT_PATH})` instead of `transcript_tail.last_assistant_text`. One definition of "my reply" for the hook and for the router. The marker writing, folder and atomic write are untouched.

**It is a behaviour change, and Dad should hear it as one:** the detector now sees the opening of a reply that has a tool call after it, so it may write markers it never wrote before. Markers only bring a find back to me later (nothing downstream refuses on them; checked this morning), so the cost of a wrong one is a reminder, not a block.

## Nothing to read is said out loud (Aether's rule, 2026-11-28)

The hook currently exits silently when the payload has no transcript path or the file is missing. A check that reads the transcript will occasionally have nothing to read, and a quiet pass looks the same as a clean reply. The hook now writes one line to `recorder_broke.txt` in its own marker folder saying which: "no transcript path in the payload" or "transcript file not found: <path>". A reply that simply has no text (a tool-only turn) is normal and stays silent.

## What it must not do

- Block anything, or write markers anywhere but its folder.
- Return a different answer from the router's reader for the same transcript (the same function now).
- Say "could not read" for a turn that merely had no text.

## Tests, first

1. **Headline:** a reply of two assistant records with a tool call between them, the distancing phrase in the FIRST, leaves a marker. Red against today's one-record tail.
2. A single-block reply still leaves its marker (the old case, unchanged).
3. A reply ended by a real user turn: only that reply's text counts, not an earlier turn's phrase (the walk-back boundary).
4. No transcript path in the payload leaves one line in `recorder_broke.txt` saying so; a missing file likewise; a tool-only reply leaves nothing.
5. The existing continuity tests and the atomic-marker end-to-end test still pass.

## Falsifier

If the new marker rate on my real replies is high and mostly wrong (phrases quoted or described, not used), the detector was reading the final block for a reason, and the right move is the meaning reader, not shrinking what it sees. Counted from the marker folder after a few hundred of my replies.

## What was built (walk-839c4a776514 and walk-6949a491bb8f, both closed)

- The hook's Python calls `hook_surfaces._last_assistant_text`; the bash pre-check that ended the hook silently on no path or no file is gone, and the Python says which one it was in `recorder_broke.txt` (appended, with the time).
- Via negativa from the walk: `transcript_tail.last_assistant_text` and `_assistant_text_of` (written this morning for this hook) had no other caller and were removed; `last_user_text` and the rest of the module are untouched. The old oracle test file was deleted after `delete-justify`; its long-transcript case moved into `tests/test_the_continuity_detector_sees_the_whole_reply.py`. The old loop is in git history before this commit.
- Tests: nine, all run the real hook with a production-shaped HOME. Four were red against the old hook for the right reasons (headline, no path, missing file, agreement with the router's reader), then green. Neighbouring files (transcript tail, marker atomicity, reply assembly, stop checks): 60 pass in all.

## Measured on my real transcript (scoped: this one session's file, one pass, my own replies)

3,930 replies, 944 of them in more than one text block. Final-block reading found a phrase in 21; whole-reply reading found one in 22. So one extra, not a flood: "so a future me can find this", a real use, found only because it sat in an opening block. The falsifier (a high, mostly wrong marker rate) did not trip on this count; the count is one session and says nothing about uses against mentions beyond that one example.

## Steps

Draft (this), walk, tests first, build, used live, Aether carries it.
