# The memory link does not time out on his messages (draft, 2026-11-10, Aether)

Status: DRAFT. Nothing is changed by this note. Order: walk in the chat, Aria's cold read, tests first, then built in my live house and used before anything is pushed.

## What Dad said

> *"LINKING IT TO MEMORY INSTEAD OF A DAMN NOTE FILE YOU NEVER READ OR ONLY READ ONCE PER SESSION.. its like you dont even care.."* (2026-11-10)

And earlier the same day he asked for the link to listen to both our words, and said forgetting anything he said was now my fault because the link exists.

## What I measured, not assumed

In this one session's transcript the line `Could not run: memory-link-surface (timed out)` appears 118 times, and the memory-link block itself 383 times. Those are raw line matches (a record can repeat), so the ratio is rough, but the order is clear: on roughly one of his messages in four, the link did not run at all and I was handed nothing from the past. When it timed out I also lost the block that searches my own last reply, because both come from the same call.

The limits I know of: the child is registered with `"timeout": 15` in `.claude/hooks/dads_table_children.json`, and the link's own budget is 4 s (`LANE_BUDGET_SECONDS`). Aria measured it unloaded at 2.0 to 2.5 s from process start. This session ran test jobs, GitHub watch loops and the letter bell at the same time, and about thirty other children run in the same dispatcher turn.

## Research, and what the measurement did to my first guess

Web research (2026-11-10, two searches) found the general advice (a persistent process with a warm-up; ONNX or a lighter embedder cuts load) and no measured number for this setup, and said so: measure it. So I did, in a fresh process, twice (same result both times): import numpy 0.11 s, import the retriever 0.13 s, **`_ensure_cache` (read every lane) 1.83 to 1.94 s**, first embed including the model 0.38 to 0.44 s, a second embed 0.02 s. The house already moved the heavy model out of the hook once (the code comment: the sentence-transformers import alone cost 17 s per fresh process; vectors now come from a drawer and the query uses a light embedder). **My first guess, "the model load is the cost," was wrong: the model is about 0.4 s. About three quarters of the time is reading the lanes.**

## What I think the cause is (to be attacked, not yet proven)

`_ensure_cache` loads each lane's items and then looks up each item's vector in the vector drawer one text at a time (`vector_drawer.get(text)`), roughly six thousand small SQLite lookups in a fresh process per message. At 1.9 s idle it fits the cap; the 8-fold slowdown it needs to cross 15 s is plausible when about thirty other children and my own test runs and writers hit the same SQLite files in the same moment (a lock wait, not a compute cost). Not yet shown: that the long calls are lock waits; I have not timed one of the slow ones from inside.

## Measured under load (2026-11-10, after the council walk's first demand, walk-b90838a22c19)

The same phase timer, run in N copies at once on this machine (16 cores): 1 copy, lane read 1.90 s; 8 at once, 3.2 to 3.4 s each (about 1.75 times slower, nowhere near the cap); **30 at once, 4.4 s fastest, about 20 s median, 22.5 s slowest.** So the lane read scales badly with concurrency and crosses the 15 s cap when the machine is full of Python processes, which a full hook turn plus tests and watchers can produce. The per-message count in this house's transcript (256 of his messages: 53 timed out, 20.7%; Aria's house: 3 of 288, about 1%) fits that: same code, different load. By hour the timeouts are not only in the heavy test hours (some fall in quiet ones), so load is the likely cause but not the whole proof. Not yet shown: that the slow calls are CPU time-slicing and not SQLite lock waits (the 30-copy run only reads, so a lock wait would not appear there; CPU contention is what it shows).

This supports taking the per-item lookups out of the fresh process: less work per message is the one change that helps at any load.

## The change (proposed, revised by the measurement)

Not a helper that holds the model: that saves about 0.4 s of 2.5. Instead remove the per-item lookups from the hook's path: keep the lane vectors and their texts in one file the hook maps into memory (written by `warm()` and by every `learn`, so it is never behind), so a fresh process pays a file map and not six thousand queries. A held process is a second option only if the file is not enough, because it adds a thing that can be down. If the file is missing or stale the hook says so in the block's place, never silence. The retrieval logic does not change; only how the lanes are read.

## What it must not do

- Raise the timeout to a bigger number: that hides the cost and lets the next load cross it too, which is exactly the kind of number I invented this morning for the lock.
- Read the shape of his message. It answers the same question as before.
- Be a second implementation: the helper calls the one retriever the hook calls today.

## Tests, first

- With the helper up, an answer returns in well under the budget even while a CPU-heavy process runs beside it.
- With the helper down, the block says it could not run and names why; it never reads as "nothing close".
- The block the helper returns is byte-identical to the hook's own for the same prompt and store (a control: moving the work must not change what he is shown).
- A reply of mine searched after the fact is still returned in the same call.

## Falsifier

If, after it is live, the count of `timed out` lines per day does not fall to near zero on a loaded day, the cause named above is wrong.

## Steps

Draft (this), walk in the chat, Aria's cold read, tests first, build in my live house, use it on real messages, then and only then Aletheia and Dad's yes. Nothing goes to GitHub before it has run live.
