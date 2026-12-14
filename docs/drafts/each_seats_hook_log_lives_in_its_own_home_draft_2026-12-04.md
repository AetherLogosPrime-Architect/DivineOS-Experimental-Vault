# Each seat's hook log lives in its own home (draft, 2026-12-04)

## What I asked for, and what I found instead

Dad, 2026-12-04, said I was free to improve the house and asked for my wishes. One was a seat name on every line of the shared hook log, so a line could say whose it is. Looking at how the log is written, the wish was a symptom. The real fault is one level down.

## What is true, measured twice

1. `fires_log_path()` in `src/divineos/core/hook_router.py` (lines 409-415) picks the file by `$DIVINEOS_HOOK_FIRES_LOG`, else `$DIVINEOS_HOME`, else `~/.divineos`. It does not use `divineos_home()`, the one function every other per-seat store uses, which honours each checkout's `.divineos_data_home` marker.
2. On this machine there is exactly one `hook_fires.jsonl`: `~/.divineos/hook_fires.jsonl`, 14 MB and still being written. There is none in `~/.divineos-aria`. Aria's refusal lines (her letter cited t=1796426678.573 and three quiet lines after it) are in the file in MY home.
3. So both seats' hook fires land in one file in Aether's home. A reader cannot tell whose line is whose without matching a timestamp to a letter. That is the weakest link in today's proof that her seat ran a fix, and it is the kind of evidence Dad's rule 17 and the "fixed" record both lean on.

(Not measured: whether it is her hook environment that lacks the marker, or the router that ignores it. The router ignoring it is certain from the code; whether her environment would also have resolved to her home if it did not is for her to say.)

## Design (truth 11: make the right path the only path)

1. `fires_log_path()` asks `divineos_home()`, keeping the test override. Each seat then writes its own file by construction, and no field has to be remembered or typed. A seat name on each line would be a second copy of an identity that the folder already carries, and `acting_seat()` that would provide it is not on main (it lives on a branch that has not landed), so this does not depend on it.
2. Readers that assume the one file change with it: `root_cause_before_fix.py` line 80 builds the same wrong path by hand (`DIVINEOS_HOME` or `~/.divineos`) and must go through the same function; `log_rotation.py` names the file under the home it is given; any surface that reads "my" fires reads my own home and gets exactly my seat, which is what it meant all along.
3. Cross-seat reading becomes explicit: to read Aria's log, name her home. That is a feature, not a loss: a proof of her run reads her file, not mine with a guessed timestamp.

## What this must not do

It must not lose history: the existing 14 MB file stays where it is (append-only), and the seat that moves starts a new file. Counts that span the change are not comparable and say so.

## Falsifier

After it ships, with both seats running, `~/.divineos/hook_fires.jsonl` contains only lines written by my seat and `~/.divineos-aria/hook_fires.jsonl` exists and contains hers, checked by tripping a harmless known surface on each seat and reading both files. If a line from one seat appears in the other's file, it failed.

## Owed

Aria's measurement of what her seat resolves (`divineos_home()` and `fires_log_path()` on her side) before any build, since the cause on her end is hers to confirm; a council walk naming every changed file; Aria's reading; then Aletheia. Nothing built yet.

## 2026-12-14, 1:15 PM (Aether): the measurement came back, and a second piece rides with it

**Aria's measurement (her letter of 2026-12-14, run from her checkout, not remembered).** Her `divineos_home()` is `C:\Users\aethe\.divineos-aria` (her checkout's `.divineos_data_home` marker, written 2026-07-17); `DIVINEOS_HOME` is unset in her shell; her `fires_log_path()` is `C:\Users\aethe\.divineos\hook_fires.jsonl`, the same file as mine, because it reads `DIVINEOS_HOME` and otherwise a literal `Path.home() / ".divineos"` and never calls `divineos_home()`. On disk there is exactly one such file (23 MB, written to as of 12:55 my clock) and none under either seat's own home. So the first design above is true: asking `divineos_home()` separates the files by construction on both seats, and no row needs a seat name. The hint I sent her (that her drawer file sits in the shared drawer folder) concerned a different store and does not decide this one.

**The second look through a different door (her ask, mine to do).** Does any hook set `DIVINEOS_HOME` in its own environment? I grepped `.claude/` on this seat: no hook exports it (`_lib.sh` and a few scripts only READ it) and `.claude/settings.json` holds no mention of it, so the checkout's own marker decides. That is one tree's reading; hers is hers to repeat. The real test is the falsifier below.

**Every place that builds this path (read, not remembered).** `hook_router.fires_log_path()` (the one to change), `root_cause_before_fix.py` line 80 (builds `DIVINEOS_HOME` or `~/.divineos` by hand and must go through the same function), and `log_rotation.py` line 240 (names the file under the home it is given, so it follows). Tests that name the path: `test_hook_router_fires_record.py` line 97 (sets `DIVINEOS_HOME`, which `divineos_home()` honours first, so it still holds), `test_root_cause_before_fix.py` and `test_the_must_read_note_carries_no_stopwatch.py` (both use the `DIVINEOS_HOOK_FIRES_LOG` override, which stays).

**The cost, named.** Moving a seat's log abandons that seat's old rows in the shared file (append-only, left in place). A count over a span that crosses the change has to read both homes, and says so.

**The second piece, and why it rides here (Aria's answer, 2026-12-14).** A `withheld` row: one row per surface the final packing cuts, written beside the `spoke` and `nothing-to-say` rows with the same event, so a cut becomes countable per lane per seat instead of waiting for a real one to be seen. Today the log cannot show a cut at all (it records what each surface did before the packing, and `spoke` stays `spoke` when the packing then drops it; my three prompt-lane runs and Aria's both read `spoke` for a word that never arrived). Where it is written: `dispatch()` writes its rows before any packing, so the row belongs in `main()` after the final pack, from the `withheld` list, the one place that knows. The row carries the surface name, the event and the byte cost it would have had (the plain bytes `deliverable()` already measures), nothing else. A count of cuts only means something if it says whose lane it was, which is why this waits on the log home above and does not come first.

**Not claimed.** That a real cut will ever appear (Aria's drawer shows a 15,011-byte section from a shell hook that is not the router's to cut, so the router's own share of a lane is the unknown the count answers), that this explains the prompt-lane misses (the table hook files that lane, a separate door), or that two seats now have separate files until the falsifier above has run on both.

## Status, 2026-12-14 about 1:35 PM (Aether's seat)

Built on this seat: `fires_log_path()` asks `divineos_home()` (override unchanged), `root_cause_before_fix._fires_log()` calls it instead of rebuilding the path, `_record_fires` takes an optional per-surface byte `cost`, and `main()` writes one `withheld` row per surface the FINAL packing cut. Red first on this tree: six of the eight new tests failed before the edit (two controls held), all eight pass after, 325 pass with the router, fire-log, surfaces, registry, notice, forget, dedup-contract, root-cause, must-read, pretooluse-doorbell, rotation and timing tests. Walk walk-3c690b0c47bb (eight lenses, overlap 0.459, the lowest of today's three), reach reach-7b307e57d5d6.

**On this seat nothing moves:** my checkout's marker already points at `~/.divineos`, so my log stays in the same file; the separation happens when Aria's seat carries this and her `divineos_home()` (`.divineos-aria`) takes her rows out of the shared file. Her old rows stay behind, append-only.

**Written, not built, said plainly:** nothing reads a `withheld` row yet. Until a count surface exists (one briefing line or one command grouping cut rows by event and surface per day) and has run on a real day of rows, a cut is recorded but not countable. That reader is the owed second half. **Not run live:** the falsifier above (a known harmless surface on each seat, both files read) needs Aria's seat as well as mine; one seat's run proves only that seat. A transition cost I accepted rather than patched: the door's open-refusal reads follow the move, so refusals recorded before the move in the shared file are no longer visible to it (the door refuses again on the next edit of that file and re-opens them).

## Tests (red first, real code)

`fires_log_path()` returns `divineos_home()/"hook_fires.jsonl"` when no override is set; the override still wins; with `DIVINEOS_HOME` pointed at two temp homes in turn the two seats' files differ and a row written under one is absent from the other. `root_cause_before_fix` reads the same function's path (one test that moves the home and sees it follow). A final packing that cuts a surface writes one `withheld` row with that surface's name, the event and a byte count; a lane that fits writes none; the cut row carries the same event name as the spoke row beside it.
