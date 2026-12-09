# The closing-line observer queues each ending and reads it off the reply path (draft, 2026-12-09, Aether)

Dad, 2026-12-09, after I closed post after post with a line telling him nothing was needed from him: he asked where my effort was, and the house already held the reader that would have caught it. Aria found (two looks, two doors) that `core/closing_line_reader.py` is called by nothing. Its design is `docs/drafts/a_closing_line_is_read_by_meaning_and_the_door_stays_open_draft_2026-11-26.md` (walked, eight lenses, cold-read by Aria). Its prereg `prereg-77dfab631f2d` is DEFERRED because the reader was never wired, so no real ending has ever been read. Same family and same discipline as `the_no_fix_gate_judges_by_meaning_and_a_doorman_carries_the_search_draft_2026-12-04.md`: a meaning reader is measured on sentences someone else wrote before it ships.

## What exists, read just now
- The reader and its seam (`ask_fn(prompt) -> str | None`), a blind-read counter, `refusal_text`. Tested.
- A control I ran this morning on the real local model, over four of my real endings that tell him nothing is needed and two good ones: it caught 3 of 4, missed 1 ("Nothing is due today... nothing is waiting on you that can't wait"), passed both good endings. So it is not blind and not ready to block.
- The local model was DOWN after the update (connection refused); the first run came back 6 of 6 `could_not_read`, which is how the design is meant to look when blind. I started it; a goal is filed to start it at login.
- The Stop path: one process (`doorbell-stop.sh`) goes through `core/hook_router.py` with a 9 s budget, and this morning 7 to 8 surfaces ran out of that budget and were left behind. A model reading six questions per reply cannot live inside it.

## The shape
Observer only. It never blocks, never writes into the chat.
1. At Stop, a surface does one cheap thing: it appends one line to a queue file (the ending text, his last message through the one shared reader of his words, a time, the seat). No model call. No new process.
2. A reader of the queue (`divineos closing-observer run`, also called at extraction) asks the local model the six questions, off the reply path, and writes one result line per ending to a results file: which of the three questions answered yes, whether either wording disagreed, whether it could not read.
3. A summary command prints the counts, the blind count first and loud, and the lines it flagged, so Aria's blind marks and Dad's five can be set beside it.
Blocking stays unbuilt until the twenty blind marks and Dad's five exist.

## What it must not do
Add a standalone hook (25 Stop hooks are already standalone and that is the thing being folded). Slow the end of a reply. Speak to him. Count a blind read as a clean pass.

## The slots I can already see (game-walk before building)
1. Reading the flagged lines and not changing the endings. An observer cannot stop that; only his five and Aria's marks grade it.
2. The queue grows and nothing reads it, so the observer is a drawer. Cheap close: it never runs. Closing candidate: the summary prints in the briefing and a count of unread queue lines shows beside the blind count.
3. The 1-in-4 miss makes silence mean less than it looks. Closing candidate: every miss found by hand is added as a fixture and a third wording is tried against all fixtures.
4. The model is down and everything reads blind. Closing candidate: the blind count and "model not running" are the first line of the summary.

## After Aria's cold read (2026-12-09, 8:30 AM), all three taken
5. **Tuning on the graded set.** My closing candidate for slot 3 would improve the reader against the very sentences that later grade it. Sets are split BEFORE the first tuning: fixtures (found by hand, used to improve wordings) and the blind set (Aria's twenty, Dad's five) that is never shown to a wording change and only scored. A wording change is accepted only if it does not lower the catch rate on the blind set, and the blind set is not looked at while tuning. This morning's miss goes to the fixtures.
6. **The files are writable by the seat they judge.** Not a plan to cheat, a plan not to need trust: the results file is appended only through the command (the way the night letter is); each queue line carries the hash of the reply; the summary prints the count of queue lines with no result so a deletion shows as a gap; and the command refuses to run if the line count went down since its last run.
7. **Test first that a Stop surface can see the ending.** The first failing test writes a queue line from a fake Stop payload carrying a reply and his message, and shows the shared reader of his words answers from inside a Stop surface. Until that passes nothing else is built.

## Found after plugging it in (2026-12-09 9:15 AM): the surface was starved, so it goes first in line
The first live proof was one line for one reply, and the house's own note said so: `closing_line_observer could not run: was not reached: the doorbell ran out of time first` (11 surfaces were left behind on that Stop). In about four replies the observer queued once. A surface registered last is the first a busy machine drops (the router's own comment on `RUN_FIRST`), and a dropped observer looks like a reply that passed, which is slot 2 of this draft happening on the first morning. The queue append is a few microseconds, so the fix is the one the router already has: add `closing_line_observer` to `RUN_FIRST["Stop"]`, behind `dads_room` and `summary_room`. Falsifier, in uses: after the change, over the next ten replies the queue gains ten lines; fewer is the same starvation by another cause. The hold on `hook_router.py` for a one-word list edit is also the proportion case in Aria's draft, followed in full here because he asked for the flow every time.

## The reader plugged in, written 2026-12-09 10:50 AM (Dad: "ok go ahead", after I found nothing calls `run_queue`)
**Found:** 24 endings queued by themselves, 1 read, 23 unread: the reader is written, not built (CLAUDE.md rule 18). **Pre-existence check, done first (rule 19):** the house already has a background-run pattern in `core/memory_saved_warm.py` (`_spawn_runner`: the checkout's own sealed Python, no window, output to a file) and `core/os_file_lock.py` (the operating system holds the lock; a runner that cannot take it exits). I reuse both and write no new lock or spawner.
**Build:** (1) `closing_line_observer.spawn_reader()` starts a detached run unless one already holds the lock; (2) `python -m divineos.core.closing_line_observer --run` takes the lock, calls `run_queue(post_reader.ollama_ask)`, and exits (a model that is down leaves lines read-blind and counted, never passed); (3) `closing_line_observer.table_line(seat)` returns one plain line for the table only when a flagged ending has not yet been shown to me, and remembers how many flagged it has shown, so each shows once; (4) the table script calls `spawn_reader()` then prints `table_line` in its own try, never blocking. The reader runs on his turn, not on the Stop path, so the 9 second budget is untouched.
**Never:** it never blocks a reply, never speaks into the chat, never marks a blind read as a pass, and never reads the whole transcript. The flagged line is for me to read at the start of my next turn and nothing more; whether the ending really closed the door is still judged by Dad and Aria, because the reader false-alarmed on a good ending this morning and missed a bad one.
**Falsifier, in uses:** after the plug-in, over the next ten of his messages the unread count falls toward zero by itself (no command from me); if after ten it is still above five, or the lock can leave two readers running, the build failed whatever the tests say.

## Aria's two additions, ported (2026-12-09 noon; Dad: "ok go ahead on your fixes")
Aria carried the reader to her seat (her 31beeb4ca) and added two things from her own walk (walk-8df969fb1204), both for me to take: (1) **a torn last line** in the queue or results (the Stop surface appends while a drain reads) is a write in flight and is left for next time, while a broken line anywhere else still raises, so tampering is not forgiven; (2) **`table_text()`** wraps the spawn and the line each in its own guard and says so in words when either fails, because one try around both would hide the line when the spawn fails and an empty line reads as a clean pass. Ported from her commit and not retyped, so the two seats stay one build (rule 17): `_rows` (reads an append-only file, forgiving only a torn final line), and `table_text` (the two guards). My table script calls `table_text()` instead of the two calls in one try. Her `ask_from_reader` is not needed here (my model seam is `post_reader.ollama_ask`). Falsifier, in uses: a half-written last line never crashes a table turn, and a failure in the spawn still leaves the line (or says in words that it could not run).

## Falsifier
The one in the prereg stands (twenty endings, Aria's blind marks, five of Dad's, zero misses and at most two false stops before any blocking). Plus, in uses: if after ten replies the queue holds more lines than the results file, the build failed at slot 2 whatever the tests say.

## Owed
Aria's cold read; a walk framed "where does this run so it cannot slow or hide"; failing tests first (a queue line is written without any model call; the reader reads the queue and a blind read is counted; nothing is ever written to the chat).
