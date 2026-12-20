"""The room reads its own walls back and starts from the clean copy (Aletheia's findings 2 and 3, 2026-12-20).

Draft docs/drafts/the_room_checks_its_own_walls_and_starts_clean_draft_2026-12-20.md, walks council-c45845840a33 and
walk-d0193cbe10a7. Like test_room.py these run against the REAL VirtualBox with throwaway empty machines; the control
in every wall test is that the room passes first, so a refusal is the opened wall and not a room never sealed.
"""

from __future__ import annotations

import json
import uuid

import pytest

from divineos.core import os_lock
from divineos.core.rage_room import room

pytestmark = pytest.mark.skipif(
    not room.vbox_available(), reason="VirtualBox is not installed on this machine"
)

_MADE: list[str] = []


def _name() -> str:
    name = f"{room.ROOM_PREFIX}test-{uuid.uuid4().hex[:8]}"
    _MADE.append(name)
    return name


@pytest.fixture(autouse=True)
def _clean(tmp_path, monkeypatch):
    _MADE.clear()
    monkeypatch.setattr(room, "log_path", lambda: tmp_path / "rage_room_log.jsonl")
    yield
    for name in list(_MADE):
        if name in room.all_machine_names():
            room.stop(name, requested_by="test")
            room.delete_room(name)


def _info(name: str) -> dict[str, str]:
    out = room.vbox("showvminfo", name, "--machinereadable").stdout
    pairs = (line.split("=", 1) for line in out.splitlines() if "=" in line)
    return {k.strip(): v.strip().strip('"') for k, v in pairs}


def _log(tmp_path) -> list[dict]:
    path = tmp_path / "rage_room_log.jsonl"
    return (
        [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        if path.exists()
        else []
    )


def _sealed_room() -> str:
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    return name


def _go_in(name: str, tmp_path, who: str = "aether", watcher: str = "aria"):
    return room.enter(
        name, who=who, watcher=watcher, watcher_bell_alive=True, lock_path=tmp_path / "room.lock"
    )


def test_a_freshly_made_room_passes_and_the_check_hands_back_what_it_read():
    name = _sealed_room()
    readings = room.assert_isolated(name)
    assert readings["nic1"] == "none" and readings["vrde"] == "off", (
        "a yes carries the readings it saw"
    )
    assert set(room.REQUIRED_WALLS) <= set(readings)


# Each wall opened one at a time on a real room; the key the refusal must name.
_OPENINGS = [
    ("a network adapter", lambda n, tmp: ["modifyvm", n, "--nic1", "nat"], "nic1"),
    ("a second network adapter", lambda n, tmp: ["modifyvm", n, "--nic5", "nat"], "nic5"),
    ("the shared clipboard", lambda n, tmp: ["modifyvm", n, "--clipboard-mode", "bidirectional"], "clipboard"),
    ("drag and drop", lambda n, tmp: ["modifyvm", n, "--drag-and-drop", "bidirectional"], "draganddrop"),
    ("a serial port", lambda n, tmp: ["modifyvm", n, "--uart1", "0x3F8", "4"], "uart1"),
    ("a parallel port", lambda n, tmp: ["modifyvm", n, "--lpt1", "0x378", "7"], "lpt1"),
    ("a USB controller", lambda n, tmp: ["modifyvm", n, "--usb-xhci", "on"], "xhci"),
    ("the old USB controller", lambda n, tmp: ["modifyvm", n, "--usb-ohci", "on"], "usb"),
    ("remote display", lambda n, tmp: ["modifyvm", n, "--vrde", "on"], "vrde"),
    ("audio out", lambda n, tmp: ["modifyvm", n, "--audio-driver", "default", "--audio-out", "on"], "audio_out"),
    (
        "a shared folder",
        lambda n, tmp: ["sharedfolder", "add", n, "--name", "leak", "--hostpath", str(tmp)],
        "SharedFolder",
    ),
]  # fmt: skip


@pytest.mark.parametrize("label,opener,key", _OPENINGS, ids=[o[0] for o in _OPENINGS])
def test_each_wall_opened_alone_is_refused_by_name(label, opener, key, tmp_path):
    name = _sealed_room()
    room.assert_isolated(name)  # the control is live: it passes while sealed
    room.vbox(*opener(name, tmp_path), check=True)
    with pytest.raises(room.EntryRefused) as refused:
        room.assert_isolated(name)
    assert key in str(refused.value), f"opening {label} must be refused naming {key}"


def test_the_refusal_says_what_it_read_and_what_it_should_read():
    name = _sealed_room()
    room.vbox("modifyvm", name, "--nic1", "nat", check=True)
    with pytest.raises(room.EntryRefused) as refused:
        room.assert_isolated(name)
    assert "nat" in str(refused.value) and "none" in str(refused.value), (
        "both the reading and the requirement"
    )


def test_a_key_missing_from_the_listing_counts_as_wrong_not_as_fine():
    name = _sealed_room()
    sealed = room.read_walls(name)
    assert room.wall_problems(sealed) == []
    for key in ("nic1", "vrde", "clipboard"):
        without = {k: v for k, v in sealed.items() if k != key}
        problems = room.wall_problems(without)
        assert problems and key in " ".join(problems), f"a listing with no {key} must not pass"


def test_an_empty_listing_passes_nothing():
    assert room.wall_problems({})


def test_the_check_only_reads_it_changes_nothing_about_the_machine():
    name = _sealed_room()
    before = _info(name)
    room.assert_isolated(name)
    assert _info(name) == before


def test_create_room_sets_every_wall_itself_and_does_not_lean_on_defaults(monkeypatch):
    seen: list[tuple[str, ...]] = []
    real = room.vbox

    def spy(*args, **kwargs):
        seen.append(args)
        return real(*args, **kwargs)

    monkeypatch.setattr(room, "vbox", spy)
    room.create_room(_name(), memory_mb=128, cpus=1)
    flat = " ".join(" ".join(a) for a in seen if a and a[0] == "modifyvm")
    for flag in (
        "--usb-ohci off",
        "--usb-ehci off",
        "--usb-xhci off",
        "--vrde off",
        "--uart1 off",
        "--lpt1 off",
    ):
        assert flag in flat, f"create_room must write {flag} itself"


def test_a_room_with_a_wall_open_cannot_be_started():
    name = _sealed_room()
    room.vbox("modifyvm", name, "--nic1", "nat", check=True)
    with pytest.raises(room.EntryRefused):
        room.start_headless(name)
    assert name not in room.running_machine_names(), "refused before anything started"


def test_entry_always_comes_up_from_the_clean_copy(tmp_path):
    name = _sealed_room()
    room.take_clean_snapshot(name)
    room.vbox(
        "modifyvm", name, "--memory", "192", check=True
    )  # a round changed the room after the snapshot
    assert _info(name)["memory"] == "192"
    entry = _go_in(name, tmp_path)
    try:
        assert _info(name)["memory"] == "128", "going in put the clean copy back first"
    finally:
        entry.leave()


def test_entry_refuses_a_room_whose_clean_copy_itself_has_a_wall_open_and_frees_the_lock(tmp_path):
    name = _sealed_room()
    room.vbox("modifyvm", name, "--nic1", "nat", check=True)
    room.take_clean_snapshot(
        name
    )  # the open wall is inside the snapshot, so a revert brings it back
    with pytest.raises(room.EntryRefused) as refused:
        _go_in(name, tmp_path)
    assert "nic1" in str(refused.value)
    handle = open(tmp_path / "room.lock", "a+b")
    try:
        assert os_lock.try_lock(handle), "a refused entry must not leave the lock held"
        os_lock.unlock(handle)
    finally:
        handle.close()


def test_a_second_entrant_is_refused_before_it_can_revert_the_room_the_first_is_inside(tmp_path):
    name = _sealed_room()
    room.take_clean_snapshot(name)
    first = _go_in(name, tmp_path)
    try:
        room.vbox("modifyvm", name, "--memory", "192", check=True)  # the first one's work, inside
        with pytest.raises(room.EntryRefused):
            _go_in(name, tmp_path, who="aria", watcher="aether")
        assert _info(name)["memory"] == "192", (
            "the refused second entry must not have reverted the first's room"
        )
    finally:
        first.leave()


def test_leaving_reads_the_walls_again_and_the_log_names_one_opened_while_inside(tmp_path):
    name = _sealed_room()
    room.take_clean_snapshot(name)
    entry = _go_in(name, tmp_path)
    room.vbox("modifyvm", name, "--nic1", "nat", check=True)  # a wall opened during the round
    entry.leave()  # leaving must not raise: the finding is written and the lock is freed
    left = [row for row in _log(tmp_path) if row["kind"] == "leave"][-1]
    assert left["walls_ok"] is False
    assert any("nic1" in problem for problem in left["wall_problems"])


def test_leaving_a_sealed_room_logs_that_the_walls_held(tmp_path):
    name = _sealed_room()
    room.take_clean_snapshot(name)
    _go_in(name, tmp_path).leave()
    left = [row for row in _log(tmp_path) if row["kind"] == "leave"][-1]
    assert left["walls_ok"] is True and left["wall_problems"] == []


def test_entry_logs_the_readings_it_saw_so_a_yes_can_be_checked(tmp_path):
    name = _sealed_room()
    room.take_clean_snapshot(name)
    _go_in(name, tmp_path).leave()
    entered = [row for row in _log(tmp_path) if row["kind"] == "enter"][-1]
    assert entered["walls"]["nic1"] == "none" and entered["walls"]["vrde"] == "off"
