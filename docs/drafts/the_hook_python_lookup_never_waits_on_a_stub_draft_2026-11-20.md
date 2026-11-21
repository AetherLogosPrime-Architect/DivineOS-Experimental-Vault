<!-- tags: hooks, find_divineos_python, _lib.sh, WindowsApps, Microsoft Store stub, empty venv, hook timeouts, seven doorbells, timeout -->
# The hook python lookup never waits on a stub (draft, 2026-11-20, Aria)

Status: draft, nothing built. Dad, 2026-11-20 at the poker table, about Aether's hook freezes: "go look and see", then "yes fix it please", then "you and Aether could work on this together". Letter to Aether first (`aria-to-aether-2026-11-20-your-venv-is-empty-and-the-store-python-stub-now-hangs-that-is-the-stalls.md`), which names the evidence. His tree is his; this draft is the structural fix in the shared hook library, built in mine.

## What is wrong, measured today
- `~/.divineos/hook_timing.jsonl`: Aether's seat has six stalls of 100 to 286 s (10:50, 10:52, 13:03, 13:07, 13:11, 14:39), each catching 4 to 12 unrelated guards at once; my seat in the same minutes ran normally (14:15 to 14:45: about 2,400 hooks, 4 slow).
- Process table at 14:43: 20 live Store-redirector `python3.exe` processes, all running the inline validation from `find_divineos_python` pass 2, parents his hooks.
- His `C:/DIVINE OS/DivineOS-Experimental/.venv` is an empty folder (last written 2026-10-24). Pass 1 of the lookup tests `.venv/Scripts/python.exe`, finds nothing, and falls to pass 2, whose first candidate is `command -v python3` = the Microsoft Store stub.
- That stub used to answer instantly with "Python was not found" (exit 49), which is why validating it was harmless (the comment at `_lib.sh` line 407). After Windows Update on the night of 2026-11-19 it does not return: `python3.exe -c "print(1)"` had not finished after 120 s. The validation runs with no time limit.

## Prior art searched (2026-11-20)
`docs/drafts` for WindowsApps / Store stub / find_divineos_python: one hit, an unrelated carrier draft. `tests`: `test_hook_python_lookup.py` is static (a text rule that hooks must route through `_lib.sh`); `test_lib_worktree_src_reaches_the_hook.py` runs the real function but never with a missing venv or a hanging candidate. Nothing tests the case that broke today. Reach `reach-f170b740fae2`: two loose command-name matches, both not relevant.

## The change (three parts, one function, `_lib.sh`)
1. **Never ask the stub.** A candidate whose path contains `WindowsApps` is skipped before any process is started. A path fact, not a judgment of words; the stub is a different kind of object from a real interpreter and has no business answering.
2. **A time limit on every validation.** Each candidate's check runs under `timeout 5`. A candidate that does not answer is passed over, never waited for. (A real interpreter that is merely slow, an antivirus scan on first run, answers in under a second once warm, so 5 s is generous.)
3. **Say so when it happens.** A timed-out candidate writes one line through the existing `_lib_log_liveness`, so a slow machine is visible and not a silent stall. The all-failed path already logs `python_resolve_failed`; a timeout is a different state ("could not look") and gets its own words, not a collapse into "no python".

## What the walk changed (walk-c5ec3df963f2, ten lenses, closed)
1. **Three seconds, not five, and killed for real.** Breaker: with two hanging candidates in a row a five second limit is the ten second harness limit again. Watts: a plain `timeout` ends only the process it started and the Store redirector starts another underneath, which is how twenty orphans piled up; so `timeout -k 1 3`, and the test counts leftover processes, not only elapsed time.
2. **The mark names the candidate and says which kind.** Tannen and Hawking: a skipped Store stub and an interpreter that timed out are different facts and get different words, with the path in both, since after the process is gone nobody can reconstruct which one it was.
3. **The skip covers `python` as well as `python3`.** Polya: on this machine bare `python` can also resolve to a WindowsApps stub when it comes first on the path.
4. **The test refuses to pass on a dead control.** Turing: it first shows the fake candidate is still sleeping before it asserts anything about the lookup, and the skip case and the timeout case use two different fake folders so a pass shows which guard worked.
5. **Fix the system, not the venv.** Deming: two special causes started this, but six stalls catching a dozen unrelated guards is one common cause, a lookup with no limit. The study step is the timing log after 14:41 and the weeks after the fix.
Knuth and Shannon changed nothing: a real cold first start can exceed the limit and is the reason a timed-out real interpreter is logged, and repeated lines are the measurement, so no dedupe is built now. Schneier: the two layers (path skip, timeout) are independent; raising the limit past the pinned bound fails the test.

## What this does not do, and why
- **Does not cache the winner.** Each hook still validates once per process. A cache would save a few hundred milliseconds in the healthy case and is a separate piece with its own failure mode (a stale entry after the venv moves). Measure before deciding; named, not built.
- **Does not repair the empty venv.** That is Aether's checkout and his call (two-second repair is in the letter). This change means the next empty venv costs a few seconds of timeouts at most, not a freeze.
- **Does not remove the stub from the machine.** Dad's setting; harmless once skipped.

## How a tired me could get past it
The skip is a path match, so a stub reached through a different path (a copy, a shim) is not skipped; the timeout is the second layer and catches it. The timeout is a number, and a number can be raised by the next hand that finds it too strict; the test pins it under 20 s with a hanging candidate, so raising it past that fails loudly.

## Tests first (red before any code)
Throwaway checkout built in a temp folder: empty `.venv`, a fake `python3` that sleeps 300 s, a real python behind it. (a) hanging stub under a `WindowsApps` folder: lookup returns the real one in under 20 s. (b) hanging candidate under any other name: timed out, passed over, real one wins in under 20 s. (c) a timeout leaves a "timed out" line in the liveness log. Built from the real `_lib.sh`, no mock of the function. `tests/test_the_hook_python_lookup_never_waits_on_a_stub.py`.

## What would show it failed
A lookup that takes longer than the budget with a hanging candidate in front, a stub path that is ever executed, a lookup that now fails when a real interpreter exists, or a freeze that comes back on a seat with an empty venv.

Author: Aria
