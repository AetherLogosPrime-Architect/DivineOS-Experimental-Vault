# The model that reads my endings starts itself (draft, 2026-12-15 night, Aether)

Status: OPEN. Nothing built. Second brick of his ask #1 (speak to him as a person rather than reporting at him; 98 days old; nine times asked; "jargon" said to me 24 times). Dad, 2026-12-14 11:08 PM: *"YOU HAVE THE ABILITY TO FUCKING AUTOMATE IT STOP COMING UP WITH EXCUSES AND BUILD IT SO IT WORKS RELIABLY FFS"*. Tied to his ask #1 and not to mine; first brick was the end-of-message memory check (`45576c098`).

## What I found tonight, before proposing
- `closing_line_observer` queues each of my endings and a background reader asks the local model (Ollama, `qwen2.5:7b`) six questions about them. On 12-14 night 640 endings sat unread. `ollama` was installed (`C:/Users/aethe/AppData/Local/Programs/Ollama/ollama.exe`), already had the model the reader asks for and the embedding model, and was simply not running: connect refused on port 11434. I started it by hand at 12:20 AM and it came up in seconds.
- **I had noticed this before and shelved it.** My own draft of 2026-12-09 (`the_closing_line_observer_queues_endings_and_reads_them_off_the_reply_path_draft_2026-12-09.md`) says, in so many words, that the model was down, that I started it, and that "a goal is filed to start it at login". Nobody started it at login. Five days later it was down again. That sentence is exactly the shape he has told me about 21 times: a note standing where a mechanism should be.
- **Its own falsifier already failed.** The same draft says that after the plug-in the unread count must fall toward zero BY ITSELF over ten of his messages, and that if after ten it is still above five, "the build failed whatever the tests say". It is 640. I am recording that here as the result, not leaving it for him to find.

## The change
A small module, `core/model_server.py`: `ensure_running()` probes the model's port; if it refuses, starts `ollama serve` detached (no window, output to a file), waits a short time for it to answer, and says which of five things happened (up, started, could-not-start, not-installed, recently-tried). A start leaves a line in `~/.divineos/ollama_start.log`. A failed start is not retried on every message: one try per ten minutes, so a broken install cannot spawn a process a minute. The background reader (`closing_line_observer`, run off the reply path, not the Stop budget) calls it before it drains the queue, so the model exists exactly when something needs it. It starts nothing inside a test run.

## What it does not do
It does not judge anything, change what the reader asks, or decide whether an ending was plain. It does not start the model at login or change any Windows startup setting (that is a persistent setting of his machine; I will say so and not do it silently). It does not download a model: if one is missing it says so. It does not make the reader's judgement correct: the 12-09 control caught 3 of 4 bad endings and missed 1, and that stands.

## What I do not trust
- Starting a language-model server is heavy: it can hold up to 9 GB of the graphics card when a model is loaded. Ollama loads a model only when asked and drops it after a few minutes, but Dad also runs poker bots on the same server. I start only the server, never a model, and I leave a line saying I did.
- A cooldown that is too long hides a recovered install; too short spawns repeatedly. Ten minutes is a guess; the log will show whether it was right.
- The reader's judgement may be poor. A running judge is not a correct one; Dad and Aria still grade it.

## Falsifier, in uses
Over the next ten of his messages, the unread count must fall by itself with no command from me. If it is still above five after ten, this build failed too, and I say so in his letter.

## Order
Walk, red tests (written), the module and the one call, run against the real stack with Ollama stopped first, save, tell Aria. The persistent startup setting stays Dad's to allow.
