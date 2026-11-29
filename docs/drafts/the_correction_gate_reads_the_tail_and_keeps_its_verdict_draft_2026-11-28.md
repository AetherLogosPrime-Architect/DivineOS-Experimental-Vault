# The correction gate reads the tail through the router's reader and keeps its verdict (draft, 2026-11-28, Aria)

Status: DRAFT. Nothing is changed by this note. Order: walk, tests first, build, used live; then Aether; then Aletheia and Dad's yes. Nothing to GitHub before it has run live (rule 17).

## Prior art, found by searching `docs/drafts` first

- `the_hooks_read_the_transcript_tail_draft_2026-11-18.md` named this hook as mine to move to the tail.
- `my_seven_stop_hooks_each_decided_draft_2026-11-17.md` item 5: **scaffold, rewrite held**. The reader version (`the_correction_gate_asks_a_reader_not_a_phrase_list_draft_2026-11-17.md`) needs the local model server, which is Dad's to allow. Until then the phrase layer stays and fires as today.
- `the_continuity_detector_sees_the_whole_reply_draft_2026-11-28.md`: the pattern for the say-so and the router's reader.

## What this change is, and what it deliberately is not

`correction-shape-v2-stop.sh` is the one Stop hook that BLOCKS (exit 2), and its phrase layer is measured at a false-fire floor of 33% (73 of 222 fires labelled false by me). Widening what it reads to the whole reply would make a blocking phrase gate fire more often on a layer that already over-fires. So this change does **not** widen. It does two things only:

1. **Speed.** Today it opens the whole transcript and parses every line (1.2 GB on this seat) to keep the last assistant record's text. It will ask `hook_surfaces._last_assistant_blocks` (the router's reader, tail-read, walks back to his last genuine message) and take the LAST block, which is the same text in every shape except one (below).
2. **Say-so.** No transcript path, or a missing file, is appended to a recorder line instead of exiting silently, the same rule as the continuity detector.

## The one difference, said plainly (corrected by the oracle test, same day)

I first wrote that a tool-only latest turn made the old loop re-judge the previous reply. **That was wrong.** The old loop overwrote `last_text` on every assistant record, tool-only ones included, so a tool-only last record left it empty and it passed. The test that kept the old loop as an oracle showed it (`old_last_text(...) == ""`), and I changed the claim instead of the test.

The real difference runs the other way: if a reply's LAST assistant record is a tool call (text with an admission, then a tool call), the old loop was blind to it by accident of that overwrite, and the router's reader returns the reply's last text block, so the gate now judges it. That is the only shape where the new gate fires and the old did not, it is pinned by its own test, and it is a small widening on a blocking phrase gate, so it goes to Dad and Aether as a behaviour change and not as a speed fix.

## Where the say-so goes

The hook has a liveness log already (`~/.divineos/hook-liveness.log`, written by `_pre_log`, JSON lines). The say-so goes there with reasons `no_transcript_path` and `transcript_not_found`, so it uses the channel this hook already owns and nothing new is created.

## Tests, first

1. A multi-block reply whose FINAL block holds an admission and whose opening is clean: still fires (same as before).
2. A multi-block reply whose OPENING holds an admission and whose final block is clean: does NOT fire (the old behaviour, kept on purpose; widening is not this change).
3. A tool-only latest turn after a reply that held an admission: does not fire (agreement with the old loop), and a reply whose last record is a tool call after an admission block: fires (the one real difference, pinned).
4. No path in the payload, and a missing file: exit 0, one line each in the liveness log naming which.
5. `stop_hook_active` still exits 0 without reading.
6. The real hook run against a long transcript returns the same verdict as the old loop on a set of shapes (old loop kept in the test as the oracle).

## Falsifier

If the tail read ever returns a different final block than the old loop for a reply that has text (not the tool-only case), the oracle test finds it. After the change, if fires per day on my own replies change by more than the double-fire cases explain, something else moved.

## Steps

Draft (this), walk, tests first, build, used live, Aether told.
