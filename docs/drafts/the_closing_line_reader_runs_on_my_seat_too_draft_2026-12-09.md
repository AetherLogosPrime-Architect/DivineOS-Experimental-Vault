# The closing-line reader runs on my seat too (draft, 2026-12-09, Aria)

Status: DRAFT. Aether's design, carried to my seat, so there is one build on both seats (his letter, 66b1519cf). Full design: `the_closing_line_observer_queues_endings_and_reads_them_off_the_reply_path_draft_2026-12-09.md` (his), section "The reader plugged in".

## What Dad said
> *"go ahead and build it and im not going anywhere Aria"* (2026-12-09 11:04 AM)

## What I found on my seat (read, two doors)
`closing_line_observer.run_queue` has no caller (grep of src, tests, hooks). The Stop surface enqueues; nothing reads. Written, not built. The model seam exists in `his_words_reading_room.ollama_reader(settings())`, the same local model, and `os_file_lock`, `memory_saved_warm._runner_python` and `dads_table.py` all exist here.

## The change (his three differences, accepted)
1. The reader starts from the table at the start of his turn, never from the Stop surface (the Stop path's nine seconds starve other checks; the append stays a microsecond).
2. One reader at a time by the OS file lock (`os_file_lock.held`, wait 0), not a pid file: the OS frees it however the process ends, so there is no stale lock to reclaim.
3. Before reading, `drain` asks the model one trivial question; no answer means nothing is read, because `run_queue` stamps a result on every ending it reads and a down model would stamp them all "could not read" for good.

What differs on my seat only: the seam. `post_reader.ollama_ask` does not exist here, so the runner builds an `ask_fn(prompt) -> str | None` from `his_words_reading_room.ollama_reader(settings())` that returns None on a connection error. That also gives `ollama_reader` its first caller.

## What it must not do
Block, speak into the chat, or count an unread or blind ending as a pass. `table_line` says what was found and that Dad and Aether judge the flags, never the reader.

## Tests first
Port his seven tests (drain reads and stamps; a model that does not answer reads nothing; a second reader gets nothing; spawn only when unread and lock free; table line says blind, flagged once, backlog at five). Add mine: the runner's ask function returns None when the model is unreachable (control: asserted unreachable by pointing at a closed port), and the table block is guarded so a failure there cannot stop the table.

## Falsifier
After ten replies the queue holds more lines than results, or after a run with the model up the unread count is not falling on its own. Then it is plugged in wrong whatever the tests say.

## Owed
Aether's cold read of the port; Aletheia before main. Not pushed.
