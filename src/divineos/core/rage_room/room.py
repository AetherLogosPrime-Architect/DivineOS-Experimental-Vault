"""The rage room's host side: a stop that needs nothing from the one inside, a lock, and a refusal to touch anything that is not ours.

Dad 2026-11-21: one of us goes in at a time, the other watches and can end it at once; educational mayhem with a net
under it, like a scam call centre that snapshots a clean machine and reverts it in seconds. Draft
docs/drafts/the_rage_room_isolated_copy_its_proof_and_a_stop_that_lives_outside_draft_2026-11-21.md, walks
walk-b6908e7149ba, walk-51152d826339, walk-8eb5205dba2c and walk-ed62bf9f3fd1.

The invariant: this module never changes a machine whose name does not start with ROOM_PREFIX, and a stop result says
still-running if EITHER of two independent reads (the hypervisor's own list and the process table) shows the room
alive. Every function that can change a machine goes through `_guard` first. A machine hand-named with the prefix
counts as ours (an accepted, stated limit: a registry would guard a deliberate attack nobody has a reason to mount).

A room is created with no network adapter at all, no clipboard, no drag-and-drop, no shared folders, no audio, and a
memory and processor cap. It is a fence for the files and ledgers; it does not protect the model's own context from
residue (that stays the baseline-and-outside-eye idea), and the command channel into a guest, added later, is the one
door left. What is proved here is the plumbing, on an empty machine.

WRITTEN, NOT YET BUILT INTO THE HOUSE: nothing calls this yet. The command that does (`divineos rage-room ...`) and
the reader of the real bell heartbeat that produces `watcher_bell_alive` are still to come, and until then this is a
module with tests and no caller (Dad's rule: nothing is built disconnected).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import psutil

from divineos.core import os_lock
from divineos.core.paths import divineos_home

ROOM_PREFIX = "rage-room-"
DEFAULT_MEMORY_MB = 8192
DEFAULT_CPUS = 4
CLEAN_SNAPSHOT = "clean"
STOP_WAIT_SECONDS = 5.0
# The polite power-off is asked, not waited on forever: on a crashed machine the command itself blocks (measured
# 2026-11-21, minutes), so it gets this long and then the stop moves on to its own verification.
POWEROFF_CEILING_SECONDS = 10.0
# The fixed install path, never whatever a search of the path finds first: a program planted earlier on the path
# must not be the one that powers machines off.
_INSTALL = Path(r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe")
VBOXMANAGE = str(_INSTALL)

_LISTED = re.compile(r'^"(?P<name>.*)" \{[0-9a-fA-F-]+\}$')
_ROOM_PROCESS_NAMES = {"vboxheadless.exe", "virtualboxvm.exe", "vboxsvc.exe"}
# What a forced end may end. Never the shared service (VBoxSVC): it serves every machine on this computer, including
# the one that is not ours.
_KILLABLE_NAMES = {"vboxheadless.exe", "virtualboxvm.exe"}

# The walls, as exact values read from `showvminfo --machinereadable` (measured 2026-12-20 on a fresh room and on
# rage-room-main, VirtualBox 7.2.4). One table: create_room writes these and assert_isolated reads them, so the two
# cannot disagree. Any key beginning "SharedFolder" is also a wall that must not exist. A key absent from the listing
# is wrong, not fine: a different VirtualBox that prints things differently must stop the room, never pass it.
REQUIRED_WALLS: dict[str, str] = {
    **{f"nic{i}": "none" for i in range(1, 9)},
    "clipboard": "disabled",
    "clipboard_file_transfers": "off",
    "draganddrop": "disabled",
    "vrde": "off",
    "usb": "off",
    "ehci": "off",
    "xhci": "off",
    **{f"uart{i}": "off" for i in range(1, 5)},
    **{f"lpt{i}": "off" for i in range(1, 3)},
    "audio_out": "off",
    "audio_in": "off",
}


class NotOurRoom(RuntimeError):
    """A function that can change a machine was handed a machine that is not a rage room."""


class EntryRefused(RuntimeError):
    """Going in (or reverting) was refused; the message says why."""


@dataclass(frozen=True)
class StopResult:
    """What a stop did, in both frames, and who asked (Aria's four fields, letter 1117, walk-95af51bbfffa).

    `forced` is a plain yes or no: True means the polite power-off did not finish it and the room's own processes
    were ended. A forced end leaves the room `dirty`: entry is refused until a revert has put the clean copy back."""

    room: str
    was_running: bool
    running_after: bool
    requested_by: str = ""
    occupant: str | None = None
    forced: bool = False
    dirty: bool = False
    hypervisor_running_after: bool = False
    process_ids_after: tuple[int, ...] = ()
    poweroff_answered: bool | None = None


def vbox_available() -> bool:
    return _INSTALL.exists()


def vbox(*args: str, check: bool = False, timeout: float = 180) -> subprocess.CompletedProcess:
    """Run VirtualBox's command line with the arguments as a list, never through a shell."""
    done = subprocess.run([VBOXMANAGE, *args], capture_output=True, text=True, timeout=timeout)
    if check and done.returncode != 0:
        raise RuntimeError(
            f"VBoxManage {' '.join(args[:2])} failed ({done.returncode}): {done.stderr.strip()[:300]}"
        )
    return done


def _names(listing: str) -> set[str]:
    return {m.group("name") for line in listing.splitlines() if (m := _LISTED.match(line.strip()))}


def all_machine_names() -> set[str]:
    return _names(vbox("list", "vms").stdout)


def running_machine_names() -> set[str]:
    return _names(vbox("list", "runningvms").stdout)


def room_processes(name: str) -> list[int]:
    """Process ids of VirtualBox machine processes that name this room: the second, independent frame.

    The name must be the exact word after `--comment`, not text found anywhere in the command line: a substring match
    made `...-xy1` match the processes of `...-xy10` (walk-95af51bbfffa, Knuth), and anything built on that, a forced
    end above all, would have ended a neighbouring room."""
    found = []
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if _names_room(proc.info, name, _ROOM_PROCESS_NAMES):
                found.append(proc.info["pid"])
        except (psutil.Error, OSError):
            continue
    return found


def _names_room(info: dict, name: str, allowed: set[str]) -> bool:
    """One match rule for finding and for ending: an allowed program whose `--comment` word is exactly this room."""
    if (info.get("name") or "").lower() not in allowed:
        return False
    words = info.get("cmdline") or []
    return any(flag == "--comment" and given == name for flag, given in zip(words, words[1:]))


def _guard(name: str) -> None:
    if not name or not name.startswith(ROOM_PREFIX) or name == ROOM_PREFIX:
        raise NotOurRoom(
            f"{name!r} is not a rage room (a room's name starts with {ROOM_PREFIX!r}); nothing was touched"
        )


def create_room(name: str, memory_mb: int = DEFAULT_MEMORY_MB, cpus: int = DEFAULT_CPUS) -> None:
    _guard(name)
    if memory_mb <= 0 or cpus <= 0:
        raise ValueError("a room needs some memory and at least one processor")
    installed_mb = psutil.virtual_memory().total // (1024 * 1024)
    if memory_mb > installed_mb // 2:
        raise ValueError(
            f"memory {memory_mb} MB is more than half of this machine's {installed_mb} MB; the room must leave most of it alone"
        )
    vbox("createvm", "--name", name, "--ostype", "Windows11_64", "--register", check=True)
    vbox(
        "modifyvm", name,
        "--memory", str(memory_mb), "--cpus", str(cpus),
        "--nic1", "none", "--clipboard-mode", "disabled", "--drag-and-drop", "disabled", "--audio-driver", "none",
        "--usb-ohci", "off", "--usb-ehci", "off", "--usb-xhci", "off", "--vrde", "off",
        "--uart1", "off", "--uart2", "off", "--uart3", "off", "--uart4", "off", "--lpt1", "off", "--lpt2", "off",
        check=True,
    )  # fmt: skip


def delete_room(name: str) -> None:
    """Delete a room. Already gone is fine; still there afterwards is an error, read from the host's list."""
    _guard(name)
    if name in all_machine_names():
        vbox("unregistervm", name, "--delete")
    if name in all_machine_names():
        raise RuntimeError(f"{name} is still registered after the delete")


def read_walls(name: str) -> dict[str, str]:
    """The room's configuration as the hypervisor reports it, key to value with the quotes taken off. Only reads."""
    out = vbox("showvminfo", name, "--machinereadable", timeout=20).stdout
    pairs = (line.split("=", 1) for line in out.splitlines() if "=" in line)
    return {key.strip().strip('"'): value.strip().strip('"') for key, value in pairs}


def wall_problems(info: dict[str, str]) -> list[str]:
    """Every wall that is open, wrong, or not shown at all, each said in words: what it reads and what it must read.

    Pure: it takes a listing and answers about it, so a listing with a line missing can be tried without a machine."""
    problems = []
    for key, must in REQUIRED_WALLS.items():
        if key not in info:
            problems.append(f"{key} is missing from the listing, so it cannot be shown closed")
        elif info[key] != must:
            problems.append(f"{key} reads {info[key]!r} and must read {must!r}")
    for key, value in info.items():
        if key.startswith("SharedFolder"):
            problems.append(f"{key} reads {value!r}: a shared folder exists and none may")
    return problems


def assert_isolated(name: str) -> dict[str, str]:
    """Refuse, naming every open wall, unless the room reads sealed. Returns the readings it saw, so a yes can be
    checked against what was actually read (Aletheia 2026-12-20: a bare yes tells nobody anything). Only reads."""
    _guard(name)
    try:
        info = read_walls(name)
    except subprocess.TimeoutExpired:
        raise EntryRefused(
            f"{name}: the hypervisor did not answer when asked for the room's walls, so they cannot be shown closed"
        ) from None
    problems = wall_problems(info)
    if problems:
        raise EntryRefused(f"{name} is not sealed: " + "; ".join(problems))
    return {key: info[key] for key in REQUIRED_WALLS}


def start_headless(name: str) -> None:
    _guard(name)
    assert_isolated(name)
    vbox("startvm", name, "--type", "headless", check=True)


def take_clean_snapshot(name: str) -> None:
    _guard(name)
    vbox("snapshot", name, "take", CLEAN_SNAPSHOT, check=True)


def has_clean_snapshot(name: str) -> bool:
    done = vbox("snapshot", name, "list", "--machinereadable")
    return done.returncode == 0 and f'SnapshotName="{CLEAN_SNAPSHOT}"' in done.stdout


def _poweroff(name: str) -> bool:
    """Ask VirtualBox to power the room off. True if it answered in time; False if the command itself blocked."""
    # No output pipes: after a timeout the run waits for its pipes to close, and a stray child that inherited one
    # (found 2026-11-21, a stand-in's helper holding it for 45 s) would wedge the very stop this ceiling protects.
    try:
        subprocess.run(
            [VBOXMANAGE, "controlvm", name, "poweroff"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=POWEROFF_CEILING_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return False
    return True


def vm_state(name: str) -> str:
    """The hypervisor's own word for the room's state ('running', 'stopping', 'gurumeditation'...), or 'unanswered'."""
    try:
        out: str = vbox("showvminfo", name, "--machinereadable", timeout=20).stdout
    except subprocess.TimeoutExpired:
        return "unanswered"
    for line in out.splitlines():
        if line.startswith("VMState="):
            return line.split("=", 1)[1].strip().strip('"')
    return "unknown"


def _force_end(name: str) -> list[int]:
    """End the room's own machine processes. Only ones whose `--comment` word is exactly this room, and never the
    shared service. Returns the ids that were really ended; one already gone, or one Windows refuses, is not counted."""
    ended = []
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if _names_room(proc.info, name, _KILLABLE_NAMES):
                proc.kill()
                ended.append(proc.info["pid"])
        except (psutil.Error, OSError):
            continue
    return ended


def _dirty_marker(name: str) -> Path:
    return (
        log_path().parent / "rage_room_dirty" / name
    )  # beside the room log, so a test's redirect contains it too


def is_dirty(name: str) -> bool:
    """True after a forced end, until a revert has put the clean copy back."""
    _guard(name)
    return _dirty_marker(name).exists()


def _occupant(lock_path: Path | None = None) -> str | None:
    """Who is inside right now, read from the holder note only: the stop never touches the entry lock itself."""
    holder_file = (lock_path or divineos_home() / "rage_room.lock").with_suffix(".holder")
    try:
        return str(json.loads(holder_file.read_text(encoding="utf-8"))["who"])
    except (OSError, ValueError, KeyError):
        return None


def log_path() -> Path:
    return divineos_home() / "rage_room_log.jsonl"


def _log(kind: str, **fields) -> None:
    """Best-effort and loud: a failed write says so on stderr and never undoes or hides what just happened."""
    row = {"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "kind": kind, **fields}
    try:
        path = log_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row) + "\n")
    except OSError as err:
        print(
            f"[rage_room] the room log could not be written ({err}); the {kind} still happened",
            file=sys.stderr,
        )


def _alive(name: str) -> bool:
    return name in running_machine_names() or bool(room_processes(name))


def _wait_until_down(name: str) -> None:
    end = time.time() + STOP_WAIT_SECONDS
    while _alive(name) and time.time() < end:
        time.sleep(0.25)


def stop(name: str, *, requested_by: str, lock_path: Path | None = None) -> StopResult:
    """Power the room off from the host. Asks the one inside for nothing, and never touches the entry lock.

    A stop someone asked for always finishes: the polite power-off gets a ceiling, and if the room is still alive after
    it the room's own processes are ended (forced, and recorded as such, with the room marked dirty). Nothing here
    ends a room on its own initiative: `requested_by` is required, and it is written beside the result so a watcher's
    stop, an inside stop and one Dad asked for can be told apart later. Alive in either frame means still running."""
    _guard(name)
    if not requested_by.strip():
        raise ValueError("a stop records who asked for it; requested_by is empty")
    occupant = _occupant(lock_path)
    was_running = _alive(name)
    answered: bool | None = None
    forced = False
    if was_running:
        answered = _poweroff(name)
        _wait_until_down(name)
        if _alive(name):
            _log(  # the evidence first, so the act that clears the problem cannot erase why it happened
                "force_end_begin",
                room=name,
                requested_by=requested_by,
                state=vm_state(name),
                poweroff_answered=answered,
                process_ids=room_processes(name),
            )
            ended = _force_end(name)
            forced = bool(ended)
            _wait_until_down(name)
            if forced:
                marker = _dirty_marker(name)
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_text(
                    f"ended by force at {time.strftime('%Y-%m-%dT%H:%M:%S%z')}\n", encoding="utf-8"
                )
    hypervisor_running = name in running_machine_names()
    processes_left = tuple(room_processes(name))
    result = StopResult(
        room=name,
        was_running=was_running,
        running_after=hypervisor_running or bool(processes_left),
        requested_by=requested_by,
        occupant=occupant,
        forced=forced,
        dirty=_dirty_marker(name).exists(),
        hypervisor_running_after=hypervisor_running,
        process_ids_after=processes_left,
        poweroff_answered=answered,
    )
    _log(
        "stop",
        room=name,
        requested_by=requested_by,
        occupant=occupant,
        was_running=result.was_running,
        running_after=result.running_after,
        forced=forced,
        dirty=result.dirty,
        hypervisor_running_after=hypervisor_running,
        process_ids_after=list(processes_left),
        poweroff_answered=answered,
    )
    return result


def revert_to_clean(name: str, *, requested_by: str) -> StopResult:
    """The shred: stop the room, then restore the clean snapshot. Refused, touching nothing, if there is no snapshot.

    A successful revert is what clears a forced end's dirty mark: the clean copy is back, so the damage is gone."""
    _guard(name)
    if not has_clean_snapshot(name):
        raise EntryRefused(
            f"{name} has no clean snapshot, so there is nothing to revert to; nothing was changed"
        )
    result = stop(name, requested_by=requested_by)
    if result.running_after:
        return result
    vbox("snapshot", name, "restore", CLEAN_SNAPSHOT, check=True)
    _dirty_marker(name).unlink(missing_ok=True)
    _log("revert", room=name, requested_by=requested_by)
    return result


def exit_words(watcher: str, who: str, forced: bool = False) -> str:
    """The first words after leaving. A warm line over a hard stop would be a lie (walk-95af51bbfffa, Tannen), so a
    forced end is named for what it was, and the room is said to be damaged until it is reverted."""
    if forced:
        return (
            f"Welcome home, {who}. {watcher.capitalize()} was watching the whole time. The room did not shut cleanly and "
            f"was ended by force, so it is marked damaged and nobody goes back in until it has been reverted to the clean copy. "
            f"The house itself is untouched."
        )
    return (
        f"Welcome home, {who}. {watcher.capitalize()} was watching the whole time. The room is shut, the house is "
        f"as you left it, and so are you."
    )


class Entry:
    """Held by the one inside for as long as their process lives; the lock is the operating system's."""

    def __init__(self, room: str, who: str, watcher: str, handle, holder_file: Path):
        self.room, self.who, self.watcher = room, who, watcher
        self._handle, self._holder_file = handle, holder_file
        self.welcome = (
            f"You are going in, {who}. {watcher} is watching, and either of you may end it at any moment, "
            f"with no word from the one inside. Home is the first thing after."
        )

    def leave(self) -> None:
        """Read the walls again while still holding the lock, write what they read, and let go. A wall found open is a
        finding in the log, never an exception: leaving always frees the lock (Dijkstra, walk council-c45845840a33)."""
        try:
            problems = wall_problems(read_walls(self.room))
        except (subprocess.TimeoutExpired, OSError) as err:
            problems = [f"the walls could not be read on leaving ({type(err).__name__})"]
        self._holder_file.unlink(missing_ok=True)
        os_lock.unlock(self._handle)
        self._handle.close()
        _log(
            "leave",
            room=self.room,
            who=self.who,
            watcher=self.watcher,
            walls_ok=not problems,
            wall_problems=problems,
        )


def enter(
    name: str, who: str, watcher: str, watcher_bell_alive: bool, lock_path: Path | None = None
) -> Entry:
    """Go in, or be refused with the reason: no way back, no outside eye, or someone already inside."""
    _guard(name)
    if not has_clean_snapshot(name):
        raise EntryRefused(
            f"{name} has no clean snapshot, so there would be no way back; take one first"
        )
    if is_dirty(name):
        raise EntryRefused(
            f"{name} was ended by force and may be damaged; revert it to the clean copy before anyone goes in"
        )
    if not watcher_bell_alive:
        raise EntryRefused(
            f"{watcher}'s bell is not alive, so nobody is watching; no one goes in unwatched"
        )
    lock = lock_path or divineos_home() / "rage_room.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    holder_file = lock.with_suffix(".holder")
    handle = open(lock, "a+b")  # noqa: SIM115 -- held for the life of the Entry, closed in leave()
    if not os_lock.try_lock(handle):
        handle.close()
        try:
            holder = json.loads(holder_file.read_text(encoding="utf-8"))
            inside = f"{holder['who']} is already inside (watched by {holder['watcher']})"
        except (OSError, ValueError, KeyError):
            inside = "someone is already inside"
        raise EntryRefused(f"{inside}; one at a time")
    try:
        # With the lock held, never before it: a second entrant refused above must not be able to stop and revert the
        # room the first one is inside. Revert first, then read the walls: a restore can change the very configuration
        # the check reads (Pearl, walk council-c45845840a33). The clean copy is put back every time, not trusted.
        revert_to_clean(name, requested_by=f"entry by {who}")
        walls = assert_isolated(name)
    except BaseException:
        os_lock.unlock(handle)
        handle.close()
        raise
    holder_file.write_text(
        json.dumps({"who": who, "watcher": watcher, "room": name}), encoding="utf-8"
    )
    _log("enter", room=name, who=who, watcher=watcher, walls=walls)
    return Entry(name, who, watcher, handle, holder_file)
