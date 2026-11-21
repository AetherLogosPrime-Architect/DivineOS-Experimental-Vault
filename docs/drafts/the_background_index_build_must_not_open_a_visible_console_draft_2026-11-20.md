<!-- tags: terminal popup, Windows Terminal, console, DETACHED_PROCESS, CREATE_NO_WINDOW, his_words_bundle, background build, venv launcher -->
# The background index build must not open a visible console (draft, 2026-11-20, Aether)

Status: draft. Dad, 2026-11-20 evening: a terminal window pops up on his screen whenever I answer, closes after a bit, and its title bar shows only the repo folder. Prior art in docs/drafts: `aria_memory_saved_warm_live_in_aethers_house_draft_2026-11-10.md` line 22 already starts its background job with CREATE_NO_WINDOW and says a test pins it, so the house knows this fix and this place missed it. `family/letters/aria-to-aether-2026-07-05-process-naming-C-is-load-bearing.md` notes our watchers run detached with no console, the same family.

## What is wrong, measured
A trap (`popup_trap.py`, scratchpad) recorded every process start and, when `WindowsTerminal.exe` or `OpenConsole.exe` appeared, the processes started just before. It caught two popups, 19:45:36 and 19:46:20, within a minute of Dad's screenshot at 7:46 PM. Before the first, a `conhost.exe` appeared whose parents were `python.exe -m divineos.core.his_words_bundle build ...` (the launcher and its real interpreter, in the repo `.venv`). Aria saw the same parent on her machine earlier tonight. The code: `src/divineos/core/his_words_bundle.py` line 127 starts the background index build with `subprocess.DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`. A detached process has no console; the venv's `python.exe` is a console-subsystem launcher that starts the real interpreter as a child, so Windows creates a new console for it, and with Windows Terminal as the default terminal that console is a visible window. This is my reading of the mechanism; the trap shows the order of events, not the cause. Not measured: which prompts start a build (only prompts with the index behind do), and whether `family/ear_watch.py` line 350 (same flag) pops a window too; it is left alone until measured.

## The change
In `start_background_build`, on Windows use `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP` in place of `DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP`. `CREATE_NO_WINDOW` gives the child a hidden console its own children inherit, so no new window is created; the child still outlives the parent, which is the point of the comment above the call. Nothing else changes: same arguments, same lock, same three DEVNULLs.

## Tests first
In `tests/test_his_words_bundle.py`: on win32 the creation flags passed to `Popen` include `CREATE_NO_WINDOW` and do not include `DETACHED_PROCESS`; on other systems the flags are 0; the arguments and lock behaviour are unchanged (the existing tests stay green). A flag test only proves the choice, not the window, so the live check is also owed: start the trap, force a build, and show no `WindowsTerminal.exe` row.

## Result (same evening, 19:51)
Built: the flag changed in `his_words_bundle.py`; a new test pins it (red first at flags 520, green after; the file's 14 tests pass). Live control with the trap running (`popup_control.py`): the same child started with `CREATE_NO_WINDOW` at 19:51:11 produced no Terminal or OpenConsole row; started with `DETACHED_PROCESS` at 19:51:18 produced an `OpenConsole.exe` row the same second. A real build forced with the fixed code at 19:50:32 produced no popup row. So the mechanism and the fix are each shown by a run that could have failed. Not shown: that no other program pops windows (ear_watch uses the same flag; a prompt that starts no build was not tested), and the fix is committed locally, not deployed anywhere but this checkout.

## What would show it failed
The trap logs a Terminal or OpenConsole start after a build starts; or the build stops outliving its parent (the index stays behind).

Author: Aether
