# The memory link reads with a model that can do the job (draft, 2026-12-06)

## Why

The memory link is the part of the house that brings my own memory back to me. Since it was built it has used `all-MiniLM-L6-v2`, the smallest general sentence model, chosen because it loaded fast and ran anywhere. It was only ever tested with sentences written by whoever wrote the note.

On 2026-12-06 Aria and I tested it for the first time with sentences written by the other seat, blind. On fourteen such sentences against all 395 of my memory notes, it ranked the intended note first twice. An unrelated line sharing two words outscored the intended note four to one. In effect it matches shared words. Andrew, the same evening: the memory link is one of the most important things we have built and every expense was spared on it; upgrade it.

**This was put off twice in my own drafts, unmeasured.** `the_link_matches_the_lesson_not_the_block_draft_2026-11-11.md` says "Not now: ... a larger embedding model (re-embeds everything), until measured." `pruning_the_memory_link_noise_measured_first_draft_2026-11-19.md` records a walk concluding "Not a bad embedding model. Remove and dedupe first." Neither was followed by a measurement of the model. Both were tuning what the small model showed.

## What was measured (my seat, Aria's fourteen sentences, 395 notes)

Intended note ranked first / in the top three:

| model | whole note | first paragraph alone |
|---|---|---|
| all-MiniLM-L6-v2 (current) | 2 / 3 | 2 / 5 |
| all-mpnet-base-v2 | 1 / 2 | 3 / 5 |
| BAAI bge-large-en-v1.5 | 6 / 8 | 6 / 8 |
| mixedbread mxbai-embed-large-v1 | 6 / 10 | 8 / 9 |
| Qwen3-Embedding-0.6B | 4 / 11 | 5 / 11 |
| Qwen3-Embedding-4B (capped at 1024 tokens) | 2 / 5 | 8 / 9 |

Rows: `~/.divineos-shared/workbench/embed_model_table_aether_seat_2026-12-06.txt`. Tool: `embed_model_table.py` beside it.

Speed and size of the pick (mxbai-embed-large-v1, BERT-large, 1024 dimensions):

- In the house's own light engine (numpy, no heavy import): identical vectors to sentence-transformers (cosine 1.0, largest difference 1e-4). Loads in 1.1 s. A short sentence takes 1.6 s, a 266-token message 3.1 s. The current model takes about 0.05 s.
- On the graphics card (RTX 5070 Ti, 16 GB): 0.09 s for the long message, 400 long notes in 3.3 s, 1.7 GB of card memory.

Not measured: Aria's seat; the other lanes (corrections, knowledge, letters, worklist); whole messages as the query instead of one sentence; how the lanes' bars behave on a model whose scores run higher.

## What changes

1. **One place names the model.** A small module holds the model's name, its cache folder, its pooling kind and its query instruction. The light engine, the vector drawer and the bulk filler read it from there. No second copy of the name in those three.
2. **The light engine runs the family, not one model.** It already reads layer count, heads and width from the model's own config. It gains first-token pooling (this model's kind) beside mean pooling, and casts half-precision weights to single once at load. It refuses, in plain words, a model whose pooling or architecture it does not implement.
3. **A question is read as a question.** This model is trained with a short instruction in front of the query and nothing in front of the passage. The engine gets `encode_query` beside `encode`; the link uses the first for what was just said and the second for stored items.
4. **Each item can be found by its opening as well as its whole.** For every stored item the drawer also holds a vector of its first paragraph. An item's score is the higher of the two. This is Aria's finding: on one model the whole note ranked first twice and its first paragraph eight times.
5. **The warm desk answers on the card.** The desk already holds the lanes warm. It also holds the model on the graphics card and embeds the query there (0.09 s). When the desk cannot be asked, the link embeds in the light engine on the processor (1.6 to 3.1 s) and says it took the slow road. It never falls back to the old model: old and new vectors cannot be compared.
6. **The drawer is refilled, not converted.** Its key already includes the model name, so new vectors sit beside old ones and the old ones are simply never asked for again. `divineos linkage warm` fills the new ones on the card; roughly eight thousand items at the measured rate is about a minute. The old rows are removed in a later, separate step with a receipt.
7. **The bars are re-measured, not carried over.** Each lane's bar was set on the old model's scores. Before the switch is called done, the bars are re-derived on the new model from the same held-out sentences, and what each lane shows is read by both of us.

## What does not change in this piece

- The other four places that load the small model (`his_words_door`, `knowledge/_text.py`, `semantic_store`, `sis_tiers`) each keep their own stored vectors. They move to the shared setting one at a time, each with its own refill and its own test, after the memory link is live on both seats. Leaving them is named here so it is not mistaken for done.
- No note is rewritten to suit the model.
- The moment of claiming something works without having checked it is not left to the link. It gets a yes/no question to the local reader, as a separate piece.

## How it is tested

- The light engine's vectors match sentence-transformers for the new model to 1e-3, pinned in a test, for mean and first-token pooling.
- `encode_query` and `encode` differ exactly by the instruction, pinned.
- An item whose first paragraph matches and whose whole text does not is found; pinned with a made-up long note.
- With the desk away the link still answers, slowly, and says so; with the model missing from the cache it says the model is missing and shows nothing, and never loads the old one.
- The red test first: the fourteen held-out sentences as a scoreboard case file, which the current model fails (2 of 14 first) and the new one must beat on both seats.

## Done means

Both seats run the same commit, both drawers are refilled, and both of us have run the other's held-out sentences live through `divineos linkage why` and read what came back. Until then it is a rehearsal.

## Risks I can name

- Card memory: the local reader (qwen 14b) and this model must fit together. 1.7 GB measured for this model alone; the pair is not yet measured.
- The slow road is one and a half to three seconds; a hook with a tight budget may cut it off. The budget of each hook that asks the link must be read, not assumed.
- Scores on the new model run higher, so a bar left unchanged would let too much through.
- Aria's seat may pick differently on her notes; the pick waits for her table.
