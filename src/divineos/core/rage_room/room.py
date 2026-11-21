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
# The fixed install path, never whatever a search of the path finds first: a program planted earlier on the path
# must not be the one that powers machines off.
_INSTALL = Path(r"C:\Program Files\Oracle\VirtualBox\VBoxManage.exe")
VBOXMANAGE = str(_INSTALL)

_LISTED = re.compile(r'^"(?P<name>.*)" \{[0-9a-fA-F-]+\}$')
_ROOM_PROCESS_NAMES = {"vboxheadless.exe", "virtualboxvm.exe", "vboxsvc.exe"}


class NotOurRoom(RuntimeError):
    """A function that can change a machine was handed a machine that is not a rage room."""


class EntryRefused(RuntimeError):
    """Going in (or reverting) was refused; the message says why."""


@dataclass(frozen=True)
class StopResult:
    room: str
    was_running: bool
    running_after: bool


def vbox_available() -> bool:
    return _INSTALL.exists()


def vbox(*args: str, check: bool = False) -> subprocess.CompletedProcess:
    """Run VirtualBox's command line with the arguments as a list, never through a shell."""
    done = subprocess.run([VBOXMANAGE, *args], capture_output=True, text=True, timeout=180)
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
    """Process ids of VirtualBox machine processes whose command line names this room: the second, independent frame."""
    found = []
    for proc in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            if (proc.info["name"] or "").lower() in _ROOM_PROCESS_NAMES and name in " ".join(
                proc.info["cmdline"] or []
            ):
                found.append(proc.info["pid"])
        except (psutil.Error, OSError):
            continue
    return found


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
        check=True,
    )  # fmt: skip


def delete_room(name: str) -> None:
    """Delete a room. Already gone is fine; still there afterwards is an error, read from the host's list."""
    _guard(name)
    if name in all_machine_names():
        vbox("unregistervm", name, "--delete")
    if name in all_machine_names():
        raise RuntimeError(f"{name} is still registered after the delete")


def start_headless(name: str) -> None:
    _guard(name)
    vbox("startvm", name, "--type", "headless", check=True)


def take_clean_snapshot(name: str) -> None:
    _guard(name)
    vbox("snapshot", name, "take", CLEAN_SNAPSHOT, check=True)


def has_clean_snapshot(name: str) -> bool:
    done = vbox("snapshot", name, "list", "--machinereadable")
    return done.returncode == 0 and f'SnapshotName="{CLEAN_SNAPSHOT}"' in done.stdout


def _poweroff(name: str) -> None:
    vbox("controlvm", name, "poweroff")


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


def stop(name: str) -> StopResult:
    """Power the room off from the host. Asks the one inside for nothing. Alive in either frame means still running."""
    _guard(name)
    was_running = _alive(name)
    if was_running:
        _poweroff(name)
        end = time.time() + STOP_WAIT_SECONDS
        while _alive(name) and time.time() < end:
            time.sleep(0.25)
    result = StopResult(room=name, was_running=was_running, running_after=_alive(name))
    _log("stop", room=name, was_running=result.was_running, running_after=result.running_after)
    return result


def revert_to_clean(name: str) -> StopResult:
    """The shred: stop the room, then restore the clean snapshot. Refused, touching nothing, if there is no snapshot."""
    _guard(name)
    if not has_clean_snapshot(name):
        raise EntryRefused(
            f"{name} has no clean snapshot, so there is nothing to revert to; nothing was changed"
        )
    result = stop(name)
    if result.running_after:
        return result
    vbox("snapshot", name, "restore", CLEAN_SNAPSHOT, check=True)
    _log("revert", room=name)
    return result


def exit_words(watcher: str, who: str) -> str:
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
        self._holder_file.unlink(missing_ok=True)
        os_lock.unlock(self._handle)
        self._handle.close()
        _log("leave", room=self.room, who=self.who, watcher=self.watcher)


def enter(
    name: str, who: str, watcher: str, watcher_bell_alive: bool, lock_path: Path | None = None
) -> Entry:
    """Go in, or be refused with the reason: no way back, no outside eye, or someone already inside."""
    _guard(name)
    if not has_clean_snapshot(name):
        raise EntryRefused(
            f"{name} has no clean snapshot, so there would be no way back; take one first"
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
    holder_file.write_text(
        json.dumps({"who": who, "watcher": watcher, "room": name}), encoding="utf-8"
    )
    _log("enter", room=name, who=who, watcher=watcher)
    return Entry(name, who, watcher, handle, holder_file)
