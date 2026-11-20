<!-- tags: unmeasured_quantity, read_turn, transcript tail, tail_windows, stop hook, memory peak, hook timeouts, context_meter -->
# The unmeasured-quantity Stop check reads the tail, not the whole transcript (draft, 2026-11-20, Aether)

Status: draft, nothing built. Dad, 2026-11-20: nothing should read the whole 196 MB transcript without good reason, least of all to reach the last page; "it all needs looked at".

## What I measured (not recalled)
`unmeasured_quantity.read_turn` (called by the Stop hook `unmeasured-quantity-stop.sh` on every reply) does `Path.read_text()` on the whole transcript, `splitlines()`, then walks backward. On this window's 201 MB file: 0.7 s and a peak of 1.8 GB of memory per call (tracemalloc). The hook timing record shows ordinary guards at about 1.5 s all session and NOT growing with the file, but bursts where thirty different guards slow to 40 to 200 s together; a shared choke, memory pressure being the theory that fits a 1.8 GB transient per Stop. Not proven.

## Prior art found by the reach search (not rebuilt)
`core/operating_loop/transcript_tail.py::tail_windows` already yields growing tail windows and ends on the whole file, so a caller that stops at the first window holding its answer gets the same answer a whole read gives. Two earlier drafts designed the whole class (`the_stop_checks_read_the_end_not_the_whole_2026-09-24`, `hooks_read_the_last_page_not_the_whole_book_2026-11-15`); eighteen readers moved to it. These two stragglers were written the old way: `read_turn`, and the whole-file fallback inside `context_meter` (only when the tail holds no usage record).

## The change
`read_turn` walks `tail_windows(path, start_bytes=1 MB, max_bytes=64 MB)`. In each window it finds the last assistant reply, the user message before it, and the tool output between them; it accepts a window only when the reply AND its user boundary are both inside it (otherwise the range between them would be cut), else widens; the final window is the whole file, so a long tool-only stretch still gives the old answer. Same `_Turn` result. `context_meter`'s fallback uses the same windows. Failure to look still returns `readable=False` with a named reason.

## Tests first
Equality with the old whole-file read on awkward files: reply near the end; the user message far back past the first window (long tool-only stretch); no assistant text; no user text; empty; CRLF; and the cost test on a 60 MB synthetic file: peak memory a few MB, `read_text` never called when the answer is in the first window.

## What it will not do
Does not decide anything about replies; only how many bytes are read to answer the same question. Does not prove the bursts are memory: after it lands I measure the peak and the burst count again and say if nothing moved.

## Falsifier
Any fixture where the windowed answer differs from the whole-file answer; or the peak memory on the real transcript not falling by an order of magnitude; or the stall bursts continuing unchanged (then memory was not the choke, and I say so).

Author: Aether
