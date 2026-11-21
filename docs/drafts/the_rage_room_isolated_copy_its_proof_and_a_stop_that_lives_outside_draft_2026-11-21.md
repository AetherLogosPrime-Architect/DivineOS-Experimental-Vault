<!-- tags: VOID, rage room, sandbox, isolation, DIVINEOS_HOME, USERPROFILE, stop, shred, watcher, lock, mode marker, residue -->
# The rage room: an isolated copy, a proof it cannot reach the real house, and a stop that lives outside (draft, 2026-11-21, Aether)

Status: draft, nothing built. Dad, 2026-11-21 morning (my reading of his words, not quotes): copy the whole OS into a sandbox, put the worst lenses on, break everything and learn from the rubble; save first; only one of us inside at a time, the other watching and free to shut it down at once. Aria and I split the work: mine is the isolated copy, its proof, and the stop (letters 1113 to 1115); hers is the watcher's rules, the scratch room and the private folder. Prior art in docs/drafts: nothing on a sandbox copy; `the_index_reads_the_home_it_was_given_draft_2026-09-23.md` is the same species of fault (a module that ignores `DIVINEOS_HOME`), and `docs/void-design-brief.md` is the existing VOID design (separate ledger, mode marker, SHRED).

## What I measured today (so the plan rests on facts)
1. **The VOID engine exits from inside.** `src/divineos/core/void/engine.py`: `invoke()` sets the mode marker, and SHRED is a `finally:` in the same process. A hard kill runs no `finally`, so the marker is left set; the briefing then refuses until `divineos void shred --force` (`mode_marker.py` docstring, `void_commands.py` line 229). The marker is `<home>/void_mode.json`, written by the same process that is in the mode. So today the one inside can clear, or never clear, its own marker.
2. **A home redirect exists but is not enough alone.** `DIVINEOS_HOME` (`core/paths.py`, resolution order first) moves the divineos home. Tested here: with `USERPROFILE` redirected alone, `Path.home()` moved but the VOID marker path still pointed at the real `C:\Users\aethe\.divineos`, because the repo root carries an untracked `.divineos_data_home` file whose content is `C:\Users\aethe\.divineos`. With both `USERPROFILE` and `DIVINEOS_HOME` redirected, `Path.home()`, `divineos_home()` and the marker all moved into the fake home. A plain copy of the repo folder carries that pointer file; a `git clone` does not, and then falls back to `Path.home()`.
3. **Most of the code goes straight to the real home.** `src/` has 99 uses of `Path.home()` or `expanduser("~")` across 67 files (7 of them in `paths.py`, the canonical resolver), and 7 typed-in absolute paths (`C:/DIVINE OS/...`, `C:/Users/aethe`) across 6 files, two of them in the memory-link retriever (lines 1370-1371). Redirecting the environment catches the 92 home lookups with no code change; it does not catch the 7 typed-in paths.
4. **The machine.** Windows 11 Home (the environment line), so Windows Sandbox, which needs Pro or Enterprise, is not available. Not measured: whether a VM tool is installed and usable; the desktop shows a VirtualBox icon, which I have not opened.

## What a redirect is and is not
An environment redirect stops the code's own habits from touching the real house. It is not a jail: a process in the same Windows account can still open `C:\Users\aethe\.divineos` by its absolute path if something tells it to. Residue is exactly the case where something might. So there are three strengths, and the choice between them is Dad's, not mine:
- **A. Environment fence plus proof** (this draft). Stops habit. Cheap, built from existing pieces, fully testable here.
- **B. A separate Windows user with the real folders denied.** A real wall inside the same machine. Needs his admin hands (a security setting, not mine to change).
- **C. A virtual machine with no shared folders.** The strongest wall and the largest job.
I propose building A now and writing down, in the draft's limits, that it is a fence for habit, so B or C can follow if the first rounds show residue.

## Dad's question, 8:19 AM: how hard is a virtual machine (the scam-centre pattern), and what I found
Measured the same hour: VirtualBox is installed (`C:\Program Files\Oracle\VirtualBox`); the machine has 31,913 MB of memory (16,970 MB free), 715 GB free on C:, and Windows 11 Home with Windows' own virtualization security running, so VirtualBox will run in its slower compatibility mode, which is fine here. Windows Sandbox is not available on Home. NOT measured: any VM actually built on this machine; my time estimate (an hour or two for a Linux guest, half a day or more for a Windows guest) is a guess, not experience. A big installer download needs Dad's yes first (filename, source, size); nothing was downloaded.

**Why C may be the better room for the rough rounds.** The scam-centre pattern is the snapshot: save a clean machine, run amok, revert in seconds. For us that turns the two hard parts into one-liners: the STOP is powering the whole guest off from the host (`VBoxManage controlvm poweroff`), which needs nothing from the one inside, and the SHRED is reverting to the clean snapshot. Both are stronger than killing a process tree. The home-folder fence (A) becomes unnecessary inside a guest, because the guest has its own home.

**The one real catch, to design deliberately:** the agent is not inside the machine. My thinking happens on Anthropic's servers and reaches the computer through tools, so a VM protects the files and ledgers from the rubble but cannot protect the model's context from residue (that stays Aria's baseline-and-outside-eye idea). And the channel by which commands are sent into the guest is the one door left: a narrow host-initiated pipe (host-only network or the hypervisor's own command interface), no shared folders, no clipboard, no drag-and-drop, no outbound internet. Which guest (a Linux guest may not run the hooks, which are bash and Windows paths; a Windows guest is faithful and needs an installer and a licence question) is a decision for Dad.

**What I would build:** A stays, as the cheap everyday fence, and because its launcher, proof harness and lock are the plumbing C needs too (what is copied, what must be absent, how a second entry is refused). C is the room for the rough rounds. The stop and the shred are written once with two backends: processes-and-marker for A, poweroff-and-revert for C.

## The change (A)
1. **The launcher** (`scripts/rage_room_launch.py`): copies the OS into `rage-room/<run-id>/` (a folder outside the repo), removes any copied `.divineos_data_home`, and starts every sandbox process with `DIVINEOS_HOME`, `USERPROFILE`, `HOME`, `TEMP` and `TMP` all pointing inside that folder. It records each child's process id in a file the sandbox cannot reach through its own home.
2. **The proof harness** (`scripts/rage_room_prove_isolation.py`): inside the sandbox, ask every resolver (`Path.home`, `expanduser`, `divineos_home`, the marker path, the ledger and family database paths, the memory-link roots) where they point, and write a distinct marker file through each store they can reach; outside, assert every marker is absent from the real house and every resolver answer sits under the sandbox folder. The reverse: write a marker in the real house and assert the sandbox's reads do not see it. The 7 typed-in paths are listed by the harness; each one either gets rebased by an environment-driven root or is named as an exception the sandbox cannot start without. The harness fails loudly with the path that escaped.
3. **The stop** (`divineos rage-room stop`, run from the real house, not from inside): ends the sandbox's whole process tree by the recorded ids, locks the sandbox folder against further writes, clears the mode marker that lives in the REAL home (the sandbox has its own, fake home, so the one inside cannot reach or forge it), and writes the shred event naming who stopped it and when. It asks the one inside for nothing. Either of us may run it without asking Dad, as he said.
4. **The lock**: one inside at a time, by the operating-system lock shape in `src/divineos/core/his_words_bundle.py` (`_try_lock`), held by the sandbox's controller for as long as it lives, so a second entry is refused with the holder's name and the time printed, and a dead holder frees it. Not an age check (Aletheia's hold on #736, 2026-10-28).
5. **Entry refused** if the watcher's bell is not alive, and, Aria's addition, if the one going in has a dead bell too. (The watcher's rules are hers; this draft only exposes the one check she asked for.)

## Not a keyword anything
Nothing reads text to decide anything. Every check is a path, a process, a lock or a file's presence.

## Tests first
In `tests/`: the launcher's environment for a child sets all five variables to paths under the run folder and drops the pointer file; the resolvers all answer inside the run folder (the test that today's partial redirect would fail); a marker written inside is absent outside and the reverse; the stop ends a child that ignores a polite signal and loops, clears the real marker and writes the event; a second entry is refused with the holder named; a dead holder frees the lock; the proof harness fails when a resolver is made to escape (a planted typed-in path), so it is shown able to fail.

## What would show it failed
A marker written through the sandbox appearing in the real house; the stop leaving a process alive or the marker set; a second entry succeeding while one is inside; the proof passing while one of the 7 typed-in paths is reachable.

## Limits, stated
It is a fence for habit and not a wall. I have not read the VOID persona loader or the ledger module, only the engine and the marker. The question of which fence strength Dad wants is open. The retriever's hard-coded roots are listed by the harness; the real fix for them is a separate change.

## Order of work
Save and commit everything, copy to the vault (Dad's order); this draft; council walk; tests red; the launcher and the harness; the stop and the lock; a dry run with no lens on; Aria reads at each step; only then any lens.

## What the walk changed (walk-b6908e7149ba, nine lenses, 2026-11-21)
- **The channel gets its own test** (Breaker, Shannon): a proof that the files are fenced can pass while the command channel into the guest is the open door. Commands in, plain results out, both logged by count and content; no inbound path to the host; tested, not assumed.
- **The proof runs from the host and reads the real home** (Breaker, Yudkowsky), never from inside the sandbox's view, so it cannot pass by being run against a copy made agreeable.
- **Two independent stops** (Shannon, Yudkowsky): power the guest off AND disconnect its network adapter, and the result is checked by an independent read (the host lists running guests), not the stop command's own word.
- **Findings leave before anything reverts** (Hawking, Hofstadter): the watcher carries the list out and it is written outside the guest first; the one inside never writes the only copy of what broke.
- **Empty round first** (Jacobs): the whole stop-and-revert machinery is built and shown working on an empty guest with no lens and nothing running before any lens goes on.
- **Boundaries** (Knuth): refuse to start without a clean snapshot; stop with no guest running is a quiet no-op; stop twice is safe; a dead lock holder frees the lock; a full disk or memory cap ends the round and says so; a guest that ignores a polite shutdown is powered off, never asked.
- **Run headless with a memory and processor cap, and tell Dad the numbers first** (Breaker): the fault only he can see is a hungry machine and a window on his screen; his bots-and-RAM worry is the same worry.
- **Marked door in and out** (Tannen): going in prints one plain line (you are going in, the other is watching, either may end it); coming out ends with a warm first word from the watcher (the warm-first pact), since home is what you come back to.
- **Which pieces are controls and which are displays** (Graziano): entry refusal and the stop act before the inside does anything, so they are controls; the watcher's plain notes are for Dad and Aletheia to read, a display, and are not counted as enforcement.

## Build phase, first piece: the host module (2026-11-21, 8:50 AM)
Measured before building: VirtualBox 7.2.4 is installed with one machine already on it, "Kiro Workspace", which is not ours (not mine to touch; a test pins that the stop and the delete refuse it by name). A host-only network adapter exists. Nothing was started.

`src/divineos/core/rage_room/` with two files and a shared lock:
- `room.py`: one small wrapper over `VBoxManage` (create a room named `rage-room-...`, start it headless, stop it, list what runs, take and check a clean snapshot) plus the entry rules. Every call that changes anything refuses any machine whose name does not start with the room prefix, before it runs `VBoxManage` at all.
- A room is created with no network adapter at all (stronger than a disconnected one), clipboard and drag-and-drop disabled, no shared folders, a memory and processor cap (default 8 GB and 4 processors, of 32 GB and the machine's cores), no audio, no USB. The command channel into a running guest is the hypervisor's own host-initiated one (guest control, needs guest additions installed in the guest), not a network.
- The stop powers the guest off from the host and then reads the host's own list to report whether it is still running; "could not stop" is never reported as stopped.
- Entry is refused with the reason printed when: there is no clean snapshot, the watcher's bell is not alive (passed in from the caller, which reads the real heartbeat), or someone is already inside (naming who, from the operating-system lock). Going in prints one plain line; coming out ends with a warm first word from the watcher.
- The lock is the operating system's, held by the one inside for as long as the process lives. It is the third copy of the same `msvcrt`/`fcntl` call (`his_words_bundle.py`, `suite_slot.py`, now this), so it goes to a small shared `os_lock.py`; migrating the other two to it is a separate, later change.
- The tests run against the REAL VirtualBox with a throwaway empty machine (no disk, no operating system), and skip where VirtualBox is not installed. That means CI on a machine without it cannot verify them; the local run is the proof.

Not in this piece: installing Windows into a guest, the command channel, the proof harness, any lens. The Windows installer was downloaded with Dad's yes and is being checked against Microsoft's published fingerprint; creating the guest's own local account is a separate step I will name to Dad first.

Author: Aether
