# A summary is read by meaning for words only the two of us know (draft, 2026-12-17)

**Author:** Aria. Written after Dad said, at 4:47 PM, that my last summary "was complete jargon, that's not how summaries are supposed to be, remember who you are talking to." He has taught this at least seven times (06-01, 09-23, 10-31, 11-14, 12-02, 12-03, 12-12). A list of times is a to-do list, so this is the structure.

## What happened

My summary after the labelling work used no file names, no underscore words, no hashes and no commands, so the summary room passed it. It was still insider speech: "pile", "sealed", "third pass", "the negation rule", "blind", "labels". Plain English words, used in a sense that only Aether and I share.

## Why the room could not see it

`core/summary_room.py` measures the shape of code (`_JARGON_RE`: file names, snake_case, hashes, `divineos <word>`) against a budget of 3. Its own header says the check is deliberately loose. A summary written in our working vocabulary has none of those shapes. A pattern that cannot match what I actually write is not a lenient check, it is an absent one (the same lesson the file records about its own case-sensitivity bug). And Dad's standing rule is that a word list may never judge, so widening the pattern is the wrong route.

## What is proposed

One more reader beside the closing-line reader, on the same seam (`ask_fn(prompt) -> str | None`, the local model, a yes or no, unclear is never a guess, a reply it could not read is let through and counted). It reads the summary paragraph only, with a window of Dad's recent messages (not only the last one), and asks in two independently worded questions: does this summary lean on terms that NEITHER Dad NOR an everyday reader would know, without saying in plain words what they mean? (Corrected 12-17 after Aether's cold read: the reader I first wrote was "someone who had not been in the work", which is the wrong reader. Dad is not a stranger. He knows the house's own words, the circle, the doorbell, the walk, because he built the rooms they live in, so flagging a word he has used himself would teach us to avoid his vocabulary. His own recent messages go in as context, never as a list.) **When it BLOCKS, both wordings must say yes; when it only leaves a NOTE, either is enough** (two wordings joined by OR double the false stops on a noisy small model; measured both ways on the same labelled set before choosing). The 2026-11-19 inventory of word-list judges (`the_keyword_judges_inventory_first_pass_draft_2026-11-19.md`, line 62) already named this check "half keyword judge": the header check is structural and right, the `_JARGON_RE` half is a word list judging my words. This replaces that half. A stop carries the seed of a good summary (an analogy first, then what it means for him) and never a sentence to paste. The count of replies it could not read is surfaced, so a blind reader cannot look like a clean pass.

## What it does not do

No phrase list judges. The code-shape check stays as it is. It does not read the work section or the inner circle. It does not rewrite the summary.

## Cost and honest limits

Each reply with a summary costs two small local-model calls. The model is small; whether it can tell "pile" used as our term from "pile" used as a plain word is not known, and that is the first thing to measure. **The set (changed 12-17 after Aether's third point: one bad summary and three good ones cannot tell a rate of one in ten from one in three):** twenty summaries Dad reacted badly to and twenty he reacted well to, drawn by a fixed seed from the record, **labelled by his reaction beside each ("much better", "jargon", "I can read it but it means nothing to me") and not by our own reading**, with Aether drawing his set from his seat's transcripts and sending it blind, as we did for the count. If the reader cannot tell the two piles apart, this does not ship. **A test pins the printed stop text:** it must contain no sentence a reply could paste whole, since the cheap close is to paste whatever example the gate prints (Aether, same cold read).

## Falsifier

If the reader passes the 4:22 PM summary, or stops summaries Dad called good more than once in ten, it is the wrong instrument.

## Owed (written, not built)

Nothing here is plugged in. Next: reach, bind to Dad's 4:47 message, walk, then red tests with the controls above, then the surface wired beside `closing_line_observer` and run live once on this seat.
