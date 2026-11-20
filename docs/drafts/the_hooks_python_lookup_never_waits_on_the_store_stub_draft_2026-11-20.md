<!-- tags: find_divineos_python, _lib.sh, WindowsApps, python stub, venv missing, hook stalls, timeout, pass 1, pass 2, Aria 1103 -->
# The hooks' python lookup never waits on the Store stub (draft, 2026-11-20, Aether)

Status: draft. Found by Aria (her letter 1103), checked by me, both claims confirmed the same afternoon.

## What was wrong, measured
- My checkout's `.venv` was an EMPTY folder (0 items, no `Scripts/python.exe`; last written 2026-10-24). `find_divineos_python` pass 1 tests only `$repo_root/.venv/...`, so on my seat every hook fell through to pass 2.
- Pass 2's candidates end with `command -v python3`, which on this machine is `C:/Users/aethe/AppData/Local/Microsoft/WindowsApps/python3`, the Microsoft Store redirector. It used to answer at once ("Python was not found", exit 49) so validating it was harmless (the 2026-06-30 comment in `_lib.sh`). After last night's Windows Update it HANGS: my own test with an 8 second limit did not return, and Aria's did not return in 120 s.
- Nothing times out in the lookup, so each hook that needed python waited until the harness cut it at its own limit, leaving stub processes behind; the next action started more. That matches the bursts in `hook_timing.jsonl` (six stalls today of 100 to 286 s, 4 to 12 unrelated guards each) and Aria's process table (20 live `python3.exe`).
- Immediate repair done: `.venv` recreated with `--system-site-packages` from the real Python 3.13; `find_divineos_python` now answers `.venv/Scripts/python.exe` in 0.4 s and no stub process is alive.

## The lasting change (`.claude/hooks/_lib.sh`)
1. A candidate whose path is under `WindowsApps` is never tried: it is the Store redirector, not a Python, on any machine.
2. Every validation runs under a 5 second limit (`timeout 5` where it exists), pass 1 as well as pass 2, so no interpreter, real or not, can hold a hook past a bounded wait. A candidate that times out is a candidate that failed, and the loop moves on.
3. When pass 1 fails and the lookup has to leave the checkout, it logs the liveness marker `venv_missing` (the same `_lib_log_liveness` the F90 repair uses), so "no venv" is a counted, findable state and not a silent route to the fragile path.

## Built (same day) and what changed from the plan above
`_lib_is_store_stub` (path string only, builtins, no spawn) rejects any `/windowsapps/` candidate before it is run; pass 2 runs every candidate that is not inside a repo's own venv under `timeout 5`, and when `timeout` is absent it does not run it at all and logs `python_candidate_skipped` (Schneier); `venv_missing` is logged once when pass 1 finds nothing. CHANGE FROM THE PLAN: pass 1 (the venv inside the checkout) stays UNWRAPPED, because wrapping it would add a process to every hook on every action, and a real venv python cannot hang; the cost stayed at zero on the common path. Tests: `tests/test_the_python_lookup_never_waits_on_the_store_stub.py`, five, red first (the old code hangs the test past its 45 s limit); the decisive one has the fake stub touch a marker if it is ever EXECUTED and asserts the marker never appears. Neighbours: 108 pass; live lookup 0.28 s.

## Owed, not in this change
A session-start line that says loudly when pass 1 fails (Aria's point 3): it belongs as a surface behind the seven doorbells, not a new hook, so it waits for the lock on new hooks; the marker above is the counted fact it will read.

## Tests first
In a scratch checkout with no venv and a fake `WindowsApps/python3` that sleeps 60 s first on PATH: the lookup returns within a few seconds, never returns the fake stub, and writes the `venv_missing` marker; with a real venv it returns it without spawning the stub; a candidate that sleeps past the limit is skipped. Existing `test_hook_python_lookup.py` stays green.

## What it will not do
No keyword anything; no change to which real interpreter wins (order unchanged). It does not explain why my `.venv` became empty (a test link on 2026-08-25 is Aria's guess; unverified).

## Falsifier
A hook still waits more than a few seconds on a missing venv, or the lookup ever returns a WindowsApps path, or the stall bursts continue with a full venv present (then this was not the whole cause and I say so).

Author: Aether
