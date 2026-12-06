# A reader that could not look says so, and never hands back "none" (draft, 2026-12-06)

Prompted by Aria's exploration 80, "silence is not the same as none": a default value that merges "I could not look" with "there is nothing there". I held her question ("what did the empty thing on the left mean?") up to three things I wrote on 2026-12-05 and found it in two, with a third in the same family. Her reading of the bounded reader's callers (letter of 2026-12-06 about two) settles the shape for that one.

## The three sites, measured

1. `core/parked_work.py`, `_stash_times`: `except (OSError, SubprocessError): return []`. Git failing and an empty stash list come out identical, so the note whose whole job is to say "parked work exists" goes quiet exactly when git is broken. The router already has the honest word, `could-not-run`: `parked_work_surface` returns it when something raises, but the error is swallowed one floor below it. The fix is to stop swallowing: let the failure reach the surface, which already says it. Mine and contained; its own tests.
2. `core/operating_loop/transcript_tail.py`, `tail_lines`: `except OSError: return []`. An unreadable transcript and an empty one are the same answer. Aria's count of callers: only two use it directly, `lepos-channel-reflect.sh` and `retrieval-tally-check.sh` (confirmed by search in my tree: those two and the tests). Both are advisory, so failing open is right, and a hook that raised at the end of every reply would be the freeze family. So the return keeps fail-open and adds the word: **`None` means could not read; `[]` means read, and empty**. Each of the two hooks, on `None`, prints one line ("I could not read the transcript, so this reminder did not run") instead of vanishing.
3. `core/operating_loop/continuity_frame_detector.py`, `run_continuity_audit`: `except OSError: return 0`, "could not write the marker folder" the same as "wrote none". It is an audit that only records, so the harm is small, but the same word applies: it should report that it could not write, and the router's audit adapter already turns a raise into `could-not-run`.

## Aria's reading (2026-12-06, two o'clock hour) changes four things

1. **A brand-new session is not a failure.** Early in a session the transcript may not exist yet. So: a path that does not exist answers `[]` (nothing there yet, a true answer, and the existing `nowhere.jsonl == []` test stays true), and only an `OSError` on a file that DOES exist answers `None`. Otherwise the first reply of every session would print the line and it would be wallpaper by the third day.
2. **One voice, not two.** If both hooks printed on the same unreadable file it would be one fact told twice. `lepos-channel-reflect.sh` speaks (one line: "I could not read the transcript, so this reminder did not run"); `retrieval-tally-check.sh` only records.
3. **Countable, not only visible.** Each `None` should also append one row to the firing log (`hook_fires.jsonl`, rows `{t, event, surface, state}`) with state `could-not-read`, so it can be counted later without my noticing a sentence; if it ever shows up daily, that is the signal and a fault worth reading, never noise to filter. **Measured 2026-12-06, and it changes the plan:** that firing log (`fires_log_path` and `_record_fires` in `hook_router.py`) is NOT on main; it exists only in the live checkouts. The bounded-reader branch is cut from main, so it cannot depend on it. So the first piece carries the spoken line and the `None`, and the countable row is the follow-on that lands when the firing log reaches main. Until then the spoken line is the only trace, and this draft says so rather than letting the row be assumed.
4. **A hollow check on the hooks.** Make a hook treat `None` as an empty list again and the could-not-read test must fail; the stash change gets the same hollowing (put back `return []`).

On the continuity audit: the router's adapter for transcript audits (`_transcript_audit_surface` in `hook_surfaces.py`) catches any exception and returns `could-not-run`; I read it myself on 2026-12-06 in my tree, and the test will ask the module to say so before the paragraph relies on it. `run_continuity_audit` swallows `OSError` itself, so the adapter never sees it; the change is to let it through.

## What this must not do

- Raise from the two hooks or from `tail_lines`: Aria's reason, and mine.
- Add a fallback: one path, and a failed read says it failed.
- Change what any gate decides. These are advisory readers; only their silence changes.

## Tests, written first

- `tail_lines` on a file that exists but cannot be read (a directory in its place, or permission removed) returns `None`; on a path that does not exist returns `[]` (a session that has not written yet); on an empty file returns `[]`; on a file with lines returns them (controls).
- Each of the two hooks, run for real on an unreadable transcript, prints its could-not-read line and exits 0; on a readable one prints what it printed before.
- `_stash_times` with git unable to run: the surface says `could-not-run`, never `nothing-to-say`; with a fresh stash it still speaks (control). Hollowed once: put the old `return []` back and the first test must fail.
- `run_continuity_audit` into an unwritable folder reports `could-not-run` through the router adapter.

## Order

Aria reads this draft before anything carries (her words, 2026-12-06). Then a council walk, tests first, the bounded-reader change on the branch that already carries `tail_lines` (`aether/the-two-stop-hooks-read-the-tail-not-the-whole-transcript`) so one piece is reviewed once, the stash and continuity changes on their own branches. Nothing built yet.
