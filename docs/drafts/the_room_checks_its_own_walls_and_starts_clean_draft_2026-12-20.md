# The room checks its own walls and starts clean (draft, 2026-12-20, Aether)

**Status: DRAFT, WALKED twice: council-c45845840a33 (fifteen lenses, loaded one by one) and the house's own closed walk walk-d0193cbe10a7 (nine lenses seated by the manager, read from delivered files, with receipts: Aristotle, Dekker, Dijkstra, Feathers, Knuth, Polya, Sagan, Schneier, Tannen), tied to Dad's "keep working" as wi-1a2945b9241. Two things the second walk added: Dekker, success is hiding the drift (33 passing tests never read the walls), so every entry and leaving writes what it read to the log; Tannen, the refusal and the log rows say in words which wall is open and what it read versus what it should read. Tests next, then the code.** Born of Aletheia's reading of `room.py` (her letter 2026-12-20 07:19, findings 2 and 3), whose fingerprints matched mine. Extends the module from `docs/drafts/the_rage_room_isolated_copy_its_proof_and_a_stop_that_lives_outside_draft_2026-11-21.md` and `the_room_stop_must_finish_on_a_crashed_machine_draft_2026-11-21.md`. Pre-existence checked 2026-12-20 ~8:50 AM: no `assert_isolated` anywhere in `src/` or `docs/drafts/`; the only `showvminfo` use is `vm_state` in `room.py`. Her finding 1 (the watcher's "I am here" proof) is NOT in this draft: it is the watcher's rule, Aria's ground, and goes to her first.

## What is wrong today (read from the code, then measured on the real room)

1. **Nothing rechecks the room's walls.** `create_room` sets the network, clipboard, drag-and-drop and audio once. After that, nothing reads the room's configuration again. A network adapter, a shared folder, a USB controller, a remote-display port or a serial port added later would pass straight through `enter`. Also `create_room` never sets USB, remote display, serial or parallel ports at all; they are whatever the defaults are.
2. **Nothing makes the room start clean.** `enter` checks that a snapshot named `clean` exists and that the forced-end marker is not set. It does not check that the room is AT that snapshot, and `Entry.leave()` does not revert. A run that ends politely after changing the guest leaves its changes for the next one.

Measured, read-only, on `rage-room-main` today (VirtualBox 7.2.4, powered off): `nic1`..`nic8` all `"none"`; `clipboard="disabled"`; `clipboard_file_transfers="off"`; `draganddrop="disabled"`; `vrde="off"`; `usb="off"`, `ehci="off"`, `xhci="off"`; `uart1`..`uart4` `"off"`; `lpt1`, `lpt2` `"off"`; `audio_out="off"`, `audio_in="off"`; no key beginning `SharedFolder` at all. `CurrentSnapshotName="clean"`, but that only says which snapshot the machine descends from, not that nothing changed since, so it cannot prove "at clean".

## The change

**A. `assert_isolated(name)`**: reads `showvminfo --machinereadable` and refuses (raises `EntryRefused`, naming every key that is wrong) unless every wall reads as the measured values above. It FAILS CLOSED: a key that is missing from the output counts as wrong, so a different VirtualBox version that prints things differently stops the room instead of passing it. Any key starting `SharedFolder` is wrong. It runs on entry, again on leaving (the result is written to the room log either way), and before `start_headless`.

**B. `create_room` sets every wall itself**: adds USB off (all three controllers), remote display off, serial and parallel ports off, so the assert is not leaning on defaults that a future VirtualBox could change. A test creates a throwaway room and shows `assert_isolated` passes it with no manual setup.

**C. Revert on entry, always, AFTER the lock is held.** `enter` takes the lock first, then calls the revert (stop, then restore `clean`), then runs `assert_isolated`, in that order (council walk council-c45845840a33: Pearl, the restore may change the very configuration the check reads, so revert first and then read; and my own catch while writing the tests, a second entrant must be refused BEFORE it can stop and revert a room the first one is inside, so the lock comes first). Any failure after the lock releases it. A room can then only ever be started from the clean copy. This replaces "check the room is at clean", which cannot be read cheaply and could be wrong. It costs seconds, both paths are right (cheap and safe are the same path), and the dirty mark clears as a side effect. CORRECTED while building: the dirty-refusal in `enter` is NOT made unreachable. It still runs first, before the lock and before any revert, on purpose (Aria, letter 1117): a forced end is a signal for a person to look at why the room crashed, so a dirty room refuses entry until someone has asked for the revert, and only a normal entry reverts by itself. The existing test `test_a_dirty_room_refuses_entry_but_never_the_stop_and_a_revert_clears_it` stays and keeps passing.

## Tests first (red before green), all against real VirtualBox with throwaway rooms like the existing 33

- a freshly created room passes `assert_isolated` (this fails today: the function does not exist);
- for each wall, one test adds that thing to a throwaway room (a network adapter, a serial port, USB, a remote-display port, a shared folder, the clipboard turned on) and `assert_isolated` refuses naming it. Each one shown able to fail;
- a missing key counts as wrong: feed the parser a listing with one line removed;
- `enter` on a room whose guest was changed after the snapshot comes up clean: change something visible to the host (an attached extra disk or a changed memory setting, which a snapshot restore puts back), enter, and read it back reverted;
- `enter` refuses when the room is not isolated, before it takes the lock and before anything starts;
- leaving re-reads the walls and logs the result; a wall opened during the run is named in the log.

## What would show it failed

A room with any of the walls open that `enter` lets through; the check passing while a key is absent from the listing; `enter` starting a room whose state differs from `clean`; the check making any change to a machine (it must only read).

## Limits, stated

The check reads configuration. It cannot see a guest-side escape (a flaw in the hypervisor itself); that stays the "keep VirtualBox current" limit Aletheia and I named. Attached media are not allow-listed here (the room still has the install ISO and the unattended-install disc attached from `C:\DIVINE OS\vm-rage-room`; read-only media, but not proved harmless): that is a follow-up, named so it is not forgotten. Not done here: her finding 1 (the watcher proof), her finding 4 (`has_clean_snapshot` text match and a stale `.holder`), the CLI that would make anything call this, and the stage-1 "hello room" itself. This module is still WRITTEN, NOT BUILT until `divineos rage-room` calls it.

## Order of work

Reach (done: `reach-a6058f75a92a`); this draft; council walk (the dynamic manager's set, report exclusions); tests red; the three changes; run all the room tests; Aria reads; Aletheia reads her three findings against the diff.
