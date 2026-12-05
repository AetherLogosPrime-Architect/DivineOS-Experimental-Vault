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
