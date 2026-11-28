# The continuity hook reads the tail of the transcript, not all of it (draft, 2026-11-28, Aria)

Status: DRAFT. Nothing is changed by this note. This is the next piece of `the_hooks_read_the_transcript_tail_draft_2026-11-18.md`, which I rediscovered today by searching `docs/drafts` as the build-flow door asks (the reach tool found nothing, the same weakness that draft recorded). Order: walk, tests first, build, measure, used live; then Aether carries it; then Aletheia and Dad's yes. Nothing to GitHub before it has run live (rule 17).

## Where the 11-18 plan stands (counted today, not recalled)

Of the 23 shell hooks that take a `transcript_path`, 14 still open the file and loop over every line; 2 use the tail reader (`m3-discipline-hierarchy.sh` and `lepos-channel-reflect.sh`, both moved). The reader exists: `core/operating_loop/transcript_tail.py` (`read_tail_records`, `tail_windows`, `last_user_text`). The 11-18 plan said what to do next: **first return exactly what the old loop returned (equivalence), and only later decide whether a hook should get the whole last reply instead of the final block.** I keep that order.

## Why `continuity-frame-detector.sh` is the next one

- Measured today (Aether's seat and mine): on a 522 MB transcript the whole-file read is about 2.4 s a run, against 0.034 s for the last 4 MB with the same 194 characters; mine is 1.2 GB.
- Both of Aether's slow PreToolUse doorbell moments this afternoon (11.4 s at 13:02:46, 9.5 s at 13:55:34) began while this hook and `lepos-channel-reflect` were running on my seat (12.4 s and 11.7 s). One log, overlap and not proof, but this hook is one of the heaviest things on the machine at the moment the other seat's doorbell is slow.
- It is in my half of the 11-18 split (Stop hooks).

## The change (equivalence first)

In the hook's inline Python, replace the loop that walks the whole file and keeps the last assistant record's text with a read of the tail: `read_tail_records(path)` (a window that grows fourfold and always ends on the whole file), then the same extraction over those records: the text blocks of the LAST assistant record, joined by a newline, exactly as the old loop. The marker folder fix and the atomic write from this morning (`e9119cb77`) stay as they are.

## What it must not do

- Change which text the detector sees. On the same transcript, the new read must return the same string the old loop returned, including the cases the old loop handles in its own way: a last record with several text blocks, a last record that is a tool result (the old loop keeps the last record that HAS text), a transcript with a truncated last line, and an empty or missing file.
- Decide the whole-reply question. The detector still judges the final block (the 37 percent finding, Aether's and my letters today). Widening it is the next piece, so Dad hears it as a behaviour change and not as a speed fix.
- Touch the marker write, the marker folder, or what is detected.

## Tests, first

1. **The oracle:** the old whole-file loop, kept in the test as a plain function, against the new read, on transcripts built to cover the cases above (several shapes, one test each). They must return the same text.
2. **A transcript larger than the tail window** whose last assistant record is near the end and whose first records are assistant text that would be the wrong answer if the reader started from the top: the new read returns the last, the same as the oracle.
3. **The end-to-end hook** (the real script, as in this morning's test): a distancing reply in the last record still leaves one whole marker.
4. **Not in the suite, by hand:** the same hook on my real 1.2 GB transcript before and after: the marker for the same reply is identical and the run time falls; measured from `hook_timing.jsonl` with both seats' sessions in the window.

## Falsifier

After it is live, the median `continuity-frame-detector.sh` end row on my seat falls from its current figure to well under 2 s, and the overlap with Aether's slow doorbell moments (checked the same way, in the same log) thins. If the median does not fall, the cost was not the transcript read and I look again before touching another hook.

## Embarrassing reading

The numbers fall because the machine is quieter, not because the read went away. The control is the 11-18 draft's: the same hook, old code and new code, back to back on the same file in the same minute.

## Steps

Draft (this), walk, tests first, build, measure, used live, Aether carries it, then the next hook on the list.
