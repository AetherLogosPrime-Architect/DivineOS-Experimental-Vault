# The room's stop must finish on a crashed machine (draft, 2026-11-21, Aether)

**Status (updated 2026-11-21, ~1:10 PM): WALKED (walk-95af51bbfffa) and WRITTEN in `src/divineos/core/rage_room/room.py` with 33 passing tests against real VirtualBox (`tests/test_room_stop_on_a_blocked_machine.py`, the older `tests/test_room.py`). NOT YET BUILT INTO THE HOUSE: nothing calls the stop outside the tests, and nothing has been pushed or audited.** What was built, in order: the exact-match process finder (red first, then green), the stop's ten-second ceiling with no output pipes, the forced end (own room only, never the shared service, never an unrequested kill), the four result fields, the dirty mark that refuses entry and never the stop, and the exit words. One finding the walk did not have: Python's timeout waits for a command's output pipes to close, so a stray child holding one wedged the stop even after the ceiling fired; the power-off now gets no pipes. **Limit, stated plainly:** the test blocks the power-off command with a stand-in program, not inside the hypervisor as the real crash did, because VirtualBox's guest processes cannot be frozen from outside (Windows refuses). **Owed:** a sweeper for throwaway test machines left behind when a test run is killed by the repo's 30-second timeout (about fifty accumulated in one afternoon); the host-memory floor (Meadows); Aria's stuck-in-"stopping" reader. Extends my earlier draft `the_rage_room_isolated_copy_its_proof_and_a_stop_that_lives_outside_draft_2026-11-21.md`, which designed the stop; this one is about the hole the first real crash found in it.

## What happened (measured, not guessed)

At about 10:00 AM the Windows install inside `rage-room-main` crashed at 54% (host log: `ERROR_NO_SYSTEM_RESOURCES`, then the machine went to GURU_MEDITATION and sat in `stopping`, holding about 7 GB). I called `room.stop("rage-room-main")`. It did not return for several minutes. I ended the three VirtualBox processes by hand after checking each command line named the room and nothing else. After that the stop reported down.

## Root cause, read from the code (src/divineos/core/rage_room/room.py)

`stop()` calls `_poweroff()`, which calls `vbox("controlvm", name, "poweroff")`. `vbox()` runs VBoxManage with `timeout=180` and lets the timeout error out. On a crashed machine the poweroff command itself blocks, so the stop waits up to three minutes and then **raises** instead of returning. The five-second wait loop and the check of both frames (the hypervisor's list and the process table) never run. The stop that was built to need nothing from the one inside also needed the hypervisor to answer, and a crashed machine does not.

## The fix, in three parts

1. **A short ceiling on the poweroff call itself** (ten seconds), with the timeout caught, so the stop always moves on to the verification step.
2. **A kill fallback**, used only after the polite poweroff and the wait both fail: end the processes `room_processes(name)` returns, i.e. VirtualBox machine processes whose command line names that room. Never the shared service process (`VBoxSVC`), which serves every machine on the computer including one that is not ours. Then wait again and re-read both frames.
3. **The result tells the truth about how it ended**: a field saying which path finished it (poweroff, or forced), written to the room log, so a forced end is never mistaken for a clean one.

## The test that must fail first

Reproduce the hang on a real machine before changing anything: start a throwaway `rage-room-test-*` machine and make its poweroff block (for example by suspending its process with the system's own suspend call). Run the old `stop()` and watch it hang or raise. Then the new one must return in under about twenty seconds with `running_after` False and the forced path recorded. Also pin: the fallback never touches a process that does not name the room, and never `VBoxSVC`.

## One open question for Aria, since the stop is shared ground

Should the kill fallback ever act without a person having asked for the stop? My lean: no. A stop somebody asked for must always finish; nothing should be killed by the room's own initiative. (Sent to her in letter 11-21 10:55 AM.)

## Changes from the council walk (walk-95af51bbfffa, nine lenses, 2026-11-21)

1. **Exact match, not substring (Knuth).** `room_processes` today matches the room's name inside the command line as a substring, so `rage-room-1` would match `rage-room-10`. The kill fallback must match the exact `--comment <name>` token, pinned by a test with both names alive. Recheck the command line immediately before each kill (a reused process id is never killed); an empty list means do nothing and say so; an already-gone process is not an error.
2. **Both frames at the end, both reported (Einstein, Shannon).** The verdict reads the hypervisor's list and the process table and the result carries both readings.
3. **A forced end marks the room dirty (Graziano).** `enter()` refuses until `revert_to_clean` has run. This is what turns the "which path ended it" field into something that controls the next step instead of a log line.
4. **Evidence before the kill (Hawking).** The log row records the hypervisor's state strings and the pids about to end, before ending them. Few bytes, high signal; never a dump of the machine's own log.
5. **The words tell the truth (Tannen).** After a forced end, the exit words say plainly that it was ended by force, the room is dirty, and a revert is required. The warm line is for a clean end only.
6. **Sprout, not edit (Feathers).** The forced end is a new separate function called at one point in `stop()`, tested alone; first a characterization test showing what `stop` does today on a blocked machine.
7. **The real test, no mock (Turing).** Suspend the real VirtualBox process with the operating system's own suspend so poweroff truly blocks. The old stop must be seen to hang or raise; the new one must return in about twenty seconds with both frames reading down.
8. **Owed as a separate piece, not folded in (Meadows).** The loop that makes crashes (the host running short of a resource with 8 GB given away) needs its own fix: refuse to start or enter the room when the host's free memory is below a stated floor.

## Aria's answer (her letter 1117, 2026-11-21) and what it adds

- **No unrequested kill, agreed, with a refinement:** "someone asked" includes the watcher's seat, with no wait for Dad, and the request is recorded with who made it, so a watcher's stop, an inside stop and a stop Dad asked for can be told apart later.
- **The case nobody is there to ask:** never kill automatically. Make it loud: a room stuck in `stopping` past a stated time shows as stuck, her watcher check reads that and says it to the human, and then the human or the watcher asks for the stop.
- **Four fields added to the result, now, before the test fixes the shape:** `requested_by`, `occupant` (who was inside when it was asked), `forced` (plain yes or no), `dirty` (after the stop). The pids recorded before a kill cover the rest.
- **Two tests she wants pinned, because the stop is shared ground:** (1) the stop must work while the one inside holds the entry lock, since a stop that needs that lock is not the watcher's stop (my earlier draft already designs the stop to live outside the lock; this pins it); (2) a dirty room must not lock out the stop, only the entry. The first real run shows the watcher stopping a room whose lock is held.
- **Ten-second ceiling:** no objection (a healthy stop took 1.2 seconds).

## What this draft does not claim

It does not say the stop is fixed. It says where the hang was measured and what would close it. Walk and tests come before any code.
