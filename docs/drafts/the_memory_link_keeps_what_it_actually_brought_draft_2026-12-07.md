# The memory link keeps what it actually brought (draft, 2026-12-07, Aria)

Reach `reach-e2585b6430b6`. Nothing built. This is my half of the send-the-wrong-book-back design that Aether wrote (`docs/drafts/i_send_the_wrong_book_back_and_star_the_right_one_draft_2026-12-07.md` in his checkout; his page says what a verdict is, this one says what has to exist before a verdict can mean anything). Nearby, read first: `the_memory_folder_lane_and_its_warm_land_on_main_draft_2026-11-23.md` and `a_saved_note_is_tested_for_waking_by_default_draft_2026-11-13.md` (both touch the link's lanes, neither keeps what arrived).

## What was seen

A verdict says "this item was wrong for THIS situation". Reading the ranker (`core/memory_linkage_retriever_v2.py`), the situation is `synthesize_topic(prompt, recent_context)` (line 603), not his message alone, and it is thrown away after the turn. `explain_turn` (line 808) re-scores from the prompt text, so it can differ from what really arrived. The one thing that is kept is `own_words_last_shown.json` (core/memory_linkage_own_words.py, line 126): item ids only, a few showings, one door. So a verdict made today would bind to a re-scored guess.

## The change: one record per retrieval, written when it happens

A new module `core/memory_link_record.py` with one writer, `write(door, topic_text, topic_vector, shown, passed_not_shown)`, called at the end of `retrieve_v2` (door `every_turn`) and after selection in the own-words door (door `own_words`). Append-only, one JSON line per retrieval, per seat, in `divineos_home()` as `memory_link_record_<date>.jsonl`. It never raises into a turn: a write that fails says so on stderr and the turn goes on, and the line says nothing was recorded rather than recording nothing quietly.

Fields:
- `situation_id` (a stable id for the row), `at`, `seat` (the seat whose home it was written in) and `home` (the path), so the record always says which home it opened.
- `door` (which door produced it).
- `topic_text` (cut to 600 characters), `topic_vector` (float16, base64), `embedding_model` (`light_embedder.MODEL_ID`, today `all-MiniLM-L6-v2`) and `dim`.
- `shown`: for each returned item: `source`, `id`, `content_key` (a hash of `_content_key`, since the key itself is the whole normalised wording), `tier`, `similarity`, `composite_rank`, `position`.
- `passed_not_shown`: the same fields for candidates that passed the bar and were cut by `TOTAL_INJECTION_CAP`.
- **CORRECTED while building:** the topic IS his message with the recent context in front of it (`synthesize_topic` returns the prompt itself when there is no context), so keeping the topic keeps his words. I had written "his message is not stored" here and told Aether so; that was wrong. His words live in ONE field (`topic_text`, cut to 600 characters), no other field copies them, and the length of the message is kept as `prompt_chars`. A test pins both facts.
- **File per door per day** (`memory_link_record_<door>_<date>.jsonl`), found by the walk's break: two writers appending to one file tore about 3% of lines in the hold log, and these rows are near four kilobytes.

## What it does not do

It does not rank, filter, mark or judge anything. It is a witness. It does not store the surfaces other doors print (the lifeline, the scoreboard). It does not delete: the record only grows, and its size is reported by the body vitals (the retention question is for the measurement slice, with real numbers).

## What this must hold under (breaks already taken from Aether's page)

- **Break 1:** the verdict binds to a stored situation, not a re-score. This is that.
- **Break 4:** `content_key` is stored so a verdict keys on the wording, not only the id.
- **Break 5:** the model id and dimension are stored; a comparison across models is refused downstream.
- **Break 6:** `passed_not_shown` is stored so "the next candidate" is a recorded fact.
- **Door map (my letter of 4:20):** `door` is a field, the lifeline and the scoreboard are untouched.

## Tests, first

1. After `retrieve_v2` on a seeded cache, exactly one row exists, with `topic_text` equal to what `synthesize_topic` produced, `shown` equal to the returned payloads (ids and content keys, in order), `embedding_model` equal to the embedder's id, and the vector round-tripping to within float16.
2. A cut candidate that passed the bar appears in `passed_not_shown` and not in `shown`.
3. The own-words door writes its own row with `door` `own_words`.
4. A write failure does not raise and says so on stderr.
5. Two seats' homes give two files, and each row names its own seat and home.
6. His message text does not appear in the file.
7. A retrieval with no embedder (could not run) writes a row that says `topic_vector: null` and why; it is not skipped.

## Falsifier

If, after this lands, I mark an item and the situation the verdict recorded is not the one that ran (different topic text from what `retrieve_v2` actually searched), the record is wrong. And if the file grows faster than the vitals can say (more than a stated size per day), the vector storage was the wrong choice and goes.

## Open

Retention and the cap on rows per day (measured after one real day). Whether `shown` for the own-words door needs its own item shape (it filters by `his_ids` and `previous`). Aether's slice 0 (parity of the existing switches) comes first and is not blocked by this.
