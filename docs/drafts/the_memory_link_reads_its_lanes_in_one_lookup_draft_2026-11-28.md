# The memory link reads its lanes in one lookup, not three thousand (draft, 2026-11-28, Aria)

Status: DRAFT. Nothing is changed by this note. Order: walk, Aether's cold read, tests first, built in my live house and used on real messages, then Aletheia and Dad's yes. Nothing goes to GitHub before it has run live (rule 17, Dad's #862).

## What Dad said

*"the real question is why the memory linkage is a hook at all? that is important enough to be made structure before anything else"* and *"this whole time i thought it was working it has not been ... the goal is to link everything you need to it so its like remembering everything you have at all times right when you need it"* (2026-11-28). He added that pruning a link does not remove the memory, that I may keep separate pools, and that where Aether and I diverged we write one new build from the best of both.

## What is already known, so it is not rediscovered

- Aether's draft `the_memory_link_does_not_time_out_on_his_messages_draft_2026-11-10.md` (in his tree, not mine): on his seat three quarters of a fresh process is reading the lanes, done as about six thousand one-at-a-time vector lookups; the model is about 0.4 s, not the cost; run as 30 copies at once the lane read goes from 1.9 s to about 20 s. It proposed a saved file mapped into memory and never built it.
- My `his_love_comes_up_without_a_match_draft_2026-11-06.md` measured per-item loading at 0.28 ms an item on my seat and built `his_words_matrix.py`-style matrices for lanes that were too large to load item by item. So the matrix design is the house's own answer for big lanes; this draft is about the seven existing small ones.
- The limits: the memory link is a child of the UserPromptSubmit dispatcher with its own cap of 15 s (`dads_table_children.json`, `dads_table.py` lines 157 to 160). My session: 90 starts, 3 never ended, median 5.2 s, p90 8.8 s, max 12.1 s, none over 15 s.

## What I measured on my seat (one quiet process; a single run unless stated)

- `_ensure_cache`: 0.74 s total. Of it, 0.56 s (76%) is inside `vector_drawer.get`, 3,033 calls at 0.18 ms each.
- The same seven loaders in `collect` mode (the mode `warm()` uses, no drawer lookups): 0.24 s for all 3,033 texts.
- One batched `vector_drawer.lookup` of those 3,033 texts: 0.02 s (three runs), 2,698 of 2,700 distinct texts found. The same texts one at a time: 0.45 s.
- `vector_drawer.lookup` already exists and is already used, in the worklist matcher (`memory_linkage_retriever.py` line 526). The lanes use the per-item `get` through `_embed_text_impl` (line 1112).
- My retriever has no `_load_letters`: letters are cut into passages by `letter_passages.build`, called from `warm()`. Aether's retriever reads about 6,300 letters in its lane (`_load_letters`, 1.77 s of his cold call). The two seats differ here.

## Revised after Aether's letter (same evening): carry his prefetch, do not build mine

Aether's retriever already does this (his `_embed_text_impl`, lines 1717 to 1727, and `vector_drawer.all_vectors()`): it reads the whole drawer once per load with one query into a dict keyed by the drawer's own key, then looks each text up in memory; measured on his seat at 0.02 to 0.03 s for 10,449 vectors, live in his house, and its comment records that one query per item cost 1.3 s of a 2.8 s load. Mine has the per-item `get` and no `all_vectors`. His is simpler than the deferred single pass below (no placeholder objects, no patching by identity) and is already proven on real messages, so **slice one is a merge: add `vector_drawer.all_vectors()` and the `_DRAWER_ALL` lookup in `_embed_text_impl` to my tree, with his tests' shape.** The deferred-pass design below is kept as the record of the alternative, not built. Whole-drawer read versus a batched `lookup` of only the needed texts: both about 0.02 s; his reads rows the lanes never ask for (10,449 in his drawer), which costs memory and nothing measurable in time, and I will measure mine before saying so.

Aether also confirmed the other half of the divergence: after the drawer, **the cost left on his seat is `_load_letters` (1.01 s of a 1.44 s loader sum, 3,907 letters)**, and my retriever has no such lane because letters are passages indexed beside the drawer. So the convergence is: his drawer prefetch into mine, my letter passages into his. His corrections loader (0.26 s for 691 rows) is an open question on both seats.

## The change as first drafted (deferred single pass; superseded by the merge above)

Read all lanes through ONE batched lookup, in the same single pass the loaders already make.

Every loader has the same shape: `embedding = _embed_text_impl(text)`, skip the item if it is None, build the item with `embedding=embedding`. (One exception, the knowledge loader at line 637, keeps a vector it already holds and only calls `_embed_text_impl` when it has none.) So:

1. A new mode, `defer`, beside `drawer` and `collect`. In `defer`, `_embed_text_impl(text)` returns a distinct placeholder object and records `placeholder -> text`. The loaders run as they do today and build their items.
2. After the loaders finish, ONE `vector_drawer.lookup` of the recorded texts.
3. Each item's placeholder is replaced by the vector found for its text, by object identity. An item whose text has no stored vector is dropped and counted in `lane_state()["missing"]`, exactly as the per-item path does now (a miss is counted, never computed in the hook). A drawer error is written to `lane_state()["drawer_error"]` exactly as now.

Expected cost on my seat, from the measurements: loaders 0.24 s plus one batch 0.02 s, about 0.26 s against 0.74 s, and one SQLite query per process instead of about 3,000, which matters most under load (Aether's 30-copy run).

The retrieval logic does not change, and neither does what is shown. This is how the lanes are read, nothing else.

## What it must not do

- Raise a timeout, or add a held process, or add a saved file. Each adds a state that can be stale or down. This one adds none.
- Change a single byte of the block shown for the same prompt and store. Moving the work must not change what he is shown.
- Compute a vector in the hook. A miss is counted and skipped, as now.
- Be a second implementation: the same loaders, the same drawer, the same threshold code.
- Touch `warm()`'s `collect` mode, which other code depends on.

## Open, and I will say so in the walk instead of guessing

- Whether a per-item `get` differs from the batch `lookup` in how it treats near-identical texts (whitespace, normalisation). The batch found 2,698 of 2,700 distinct texts; two were not found, and I have not checked whether the per-item path also misses exactly those two.
- Whether the batch helps as much under load as the connection-count argument says. I have not run a load test; the draft claims it only as an argument until I do.
- Aether's `_load_letters` lane. Whether it needs this change or the saved-file design is his number to give, from his seat.
- Pruning and pools (Dad, 2026-11-28): a pruned link must survive a rebuild and be restorable, and the memory itself must stay in the store. Not part of this slice, but the design must not make it harder; the prefetch only changes how vectors are read, so it does not.

## Tests, first

1. The block for a fixed prompt, store and drawer is byte-identical before and after (the control; recorded from today's code first).
2. The drawer is queried once for the lanes, not once per item (a call-count test on `vector_drawer.get` and `vector_drawer.lookup`).
3. A text with no stored vector is dropped and counted, and `lane_state()["missing"]` matches the per-item path on the same input.
4. A drawer error is reported in `lane_state()`, never as an empty lane.
5. A cold fresh process loads the lanes measurably faster than the per-item path on the same store (a timing test with a wide margin, or a call-count only if timing is too noisy for CI).
6. `warm()`'s `collect` mode still collects exactly the same texts.

## Falsifier

After it is live, the first-call time on my seat falls from about 1.0 s toward about 0.5 s, and `memory-link-surface.sh` runs that never end fall toward zero on a loaded day. If the first-call time does not fall, the cost was not the per-item lookups and this change is wrong.

## Steps

Draft (this), walk, Aether's cold read, tests first, build in my live house, use it on real messages, then Aletheia and Dad's yes. The deadline-from-launch and last-good-result pieces are Aether's half and are not in this slice.
