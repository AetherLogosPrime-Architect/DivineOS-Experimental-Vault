<!-- tags: popups, console window, DETACHED_PROCESS, CREATE_NO_WINDOW, warm desk, model server, ollama, windows terminal, his screen, venv launcher -->
# The background starters must not open a window on his screen (draft, 2026-12-16, Aether)

Status: draft. Prior art, found by searching docs/drafts before writing: `the_background_index_build_must_not_open_a_visible_console_draft_2026-11-20.md` already measured this mechanism, fixed it in `his_words_bundle.py`, and showed it with a live control (the same child started with `CREATE_NO_WINDOW` produced no window; with `DETACHED_PROCESS` it produced an `OpenConsole.exe` row the same second). It left `family/ear_watch.py` line 350 "unmeasured". `aria_memory_saved_warm_live_in_aethers_house_draft_2026-11-10.md` line 22 says the warm desk starts with `CREATE_NO_WINDOW` and a test pins it; the code now says otherwise (see below). So this draft adds nothing new about the mechanism. It is the same fix in the places that still carry the old flag, plus a test over the whole tree.

## What Dad said

2026-12-16 about 9:49 AM: *"i keep getting command windows that are popping up on the screen and i can barely type.."* and, after I asked to watch for them, *"yes 10 of them flashed before you even started thinking so the monitor is needed"*. Earlier reports of the same kind: 06-28, 07-14, 10-08, 10-21, 11-20.

## What I measured this morning (two monitors, 09:57 to 10:12, logs in the session scratchpad)

Eight new Windows Terminal windows in four minutes, each timed to a model load by the closing-line reader. Their owner chain was the Ollama server I started at 00:30 through `model_server._spawn`, and the programs it launches (`llama-server.exe`, `ollama.exe gpu-discover`). One at 10:07:56 came from the other seat's `closing_line_observer --run`, because the model is shared. I restarted Ollama hidden by hand at 10:08 and forced a model load: no window, and the monitors caught nothing more until they ended. Also earlier: a visible Windows Terminal running `python.exe -m divineos.core.warm_desk` (the memory helper), started by a Stop hook, killed when Dad closed it, restarted by the next Stop: a loop.

## Why

`DETACHED_PROCESS` leaves the new process with no console. Any console program that process then launches (the venv's launcher python, Ollama's runners) gets a NEW console, and with Windows Terminal as the default terminal that console is a visible window. `CREATE_NO_WINDOW` gives a hidden console that children inherit. I wrote `model_server._spawn` on 12-15 with the old flag even though my own 11-20 draft had named the fault: the fix lived in one file and nothing made the next starter safe.

## The change

1. `src/divineos/core/model_server.py` `_spawn`: creation flags `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, no `DETACHED_PROCESS`.
2. `src/divineos/core/warm_desk.py` `start_detached`: same.
3. A test that reads every file under `src/divineos/` and fails if any spawner passes `DETACHED_PROCESS` as a flag (a comment naming it is allowed). This turns the 11-20 lesson into a structure: the next starter cannot repeat it without a red test.
4. A note to Aria about `family/ear_watch.py` line 350, same flag; hers to measure and fix.

## What would show it failed

A new Windows Terminal or OpenConsole row after a helper or model start, or the model or helper no longer outliving its starter. A flag test proves the choice, not the window, so the live check is also owed: restart Ollama through `ensure_running` itself (not by hand) with a trap running and show no row.

## Result (same afternoon, 15:19)

Committed locally as `0cb5fe9ed`: the two flags changed. The new test failed red on exactly `model_server.py:144` and `warm_desk.py:204` before the change and passes after. Live check with a monitor counting new Windows Terminal and OpenConsole processes (script and log in the session scratchpad): I stopped the Ollama server I had started by hand and started it again through the changed `_spawn`; it answered and loaded the model, no new terminal process. I stopped my checkout's memory helper and started it through the changed `start_detached`; it was alive (launcher plus interpreter), listening on its port, and again no new terminal process. The same monitor caught eight this morning, so it can see them.

Not shown: that the Stop hook's own path (a real turn ending) starts the helper without a window, and that no other program opens windows; `family/ear_watch.py` line 350 is Aria's to measure. Not published anywhere; this checkout only.

Author: Aether
