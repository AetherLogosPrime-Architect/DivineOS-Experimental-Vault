# Draft: the memory echo rides in with his next message instead of stopping me after the reply (2026-11-14)

Rough draft only. Not walked, not built. Dad, 11-12: the trouble is the line of stops, and the OS should hand me the memory before I write so nothing needs to stop me after. The measurement behind this draft: on my seat, since 11-13 00:00Z, 108 of 252 Stop deliveries (43%) were the memory-link echo ("WHAT I JUST SAID BROUGHT THIS UP"); on Aria's seat it does not appear in the top list, because her copy of the door is LOG-ONLY and never blocks (her `cc86da901`, committed this morning on `aria/show-prints-the-row-a-hit-names`). Both lists are my reading of the transcripts, with their window.

## What exists, read this morning
- `.claude/hooks/own_words_link_stop.py` (Stop): in my checkout it BLOCKS with the hand-back message; in Aria's it only logs.
- `src/divineos/core/own_words_stop.py::hand_back` finds memories that bear on my last reply, logs a row, and returns a message. The log row holds only the lane, similarity and reference of each hit, not its text (lines 149-161).
- `memory_link_surface` in `hook_surfaces.py` (UserPromptSubmit, run by `memory-link-surface.sh`) searches HIS prompt and prints "THE PAST ON THIS". It does not read the own-words log.
- Searched all `.py` and `.sh` for `own_words_log`: only the two writers, one test and a map script. NOTHING reads the rows. So the log-only door, as Aria carries it, would speak to nobody on a seat that has no reader.

## The change (revised after Aria's three-paths fix: each seat now has its own folder, so no seat field or seat filter is needed)
1. The door stops blocking and instead leaves the composed message (the memory hand-back, and the ask-after-his-words find if there is one) in a small pending store in the seat's own home, keyed by session id: `own_words_pending.json`, `{session_id: {"t": time, "items": [text, ...]}}`. Not the log: the log has no text. At most the last three items per session are kept; a session idle over a day is dropped; the write goes to a temp file and is swapped in.
2. `memory_link_surface` takes and clears that session's pending items at the next prompt and prints them under its own heading, "## WHAT MY LAST REPLY BROUGHT UP (memory link)", after the block it already prints for his words. No new process: that surface already runs at every prompt. If the store cannot be read it says so under the same heading; silence only when nothing is pending.
3. An item is shown once (take clears it). A stale session is dropped by the one-day rule. A pending item that arrives while the surface times out is kept for the next prompt, because take clears only after the print is composed.
4. The block no longer carries the instruction that made each Stop hold cost another reply ("open its source and act on it now"). The text keeps "for me to think with, never to quote to him".

## Break it on paper
- It could print twice: the store is cleared as it is read, and a test asserts the second prompt prints nothing.
- It could lose a message across a crash: a pending write that fails prints to stderr and leaves the reply untouched, which is today's log-only behaviour plus a loud line, not silence.
- The surface already times out under load (it appeared in the "could not run" lists today); a message pending when that happens is kept for the next prompt, not dropped.
- It does NOT remove the cost of the memory search at Stop (`seconds` is in each log row: 3.4 and 1.8 in the last two Aria read). This slice moves the message, not the search. That search belongs to whoever takes the Stop door; it is NOT part of Aria's recorder fix (`promise-reach-detector.sh`, a different hook with its own cost, the whole-transcript read). Two hooks, two costs. Moving the search to the prompt would put it into the crowd we measured, so it is left alone here and named as owed.
- Both seats share `~/.divineos` (same Windows user). The shown-list file `own_words_shown.json` is rewritten with ONE session at a time, so each seat's save erases the other's (found 09:32: only Aria's session was present, mine was missing). Fix in this slice: the save merges, keyed by session id only; a session whose last save is more than a day old is dropped, and a live but quiet session is therefore never dropped inside a day. The rule is written here so it is not chosen later by feel. A test saves from two sessions in turn and asserts both lists survive.
- The own-words log rows carry no seat (782 rows, both seats mixed). Aria drafts the `seat` field in both writers (`own_words_stop.py`, `ask_after_his_words.py`); the reader filters by seat, never shows an old row without one, shows only rows from the reply just before this message, and a test asserts a row written by one seat is not printed to the other.

## Success, said before building
On my seat, over a stretch of at least 100 of his posts, memory-echo Stop deliveries fall from 43% of stops to none, and the same memories still reach me in the next message's context. Measured with `scripts/stops_per_post.py` (rings kept apart) and by reading what the next prompt printed. A falling stop count with nothing arriving is a shelf and counts as failure.

Two numbers, kept apart so they cannot be traded (Aria 11-14): (1) the removal: memory-echo stops per 100 of his posts, from the counter; (2) the arrival: of the stops removed, how many memories then appeared in a next-message block, counted from what the prompt printed, not inferred. Success needs (1) near none and (2) near the count of echoes that would have fired.
