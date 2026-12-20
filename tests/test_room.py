"""The rage room's host side: a stop that needs nothing from the one inside, a lock, and a refusal to touch anything that is not ours.

Dad 2026-11-21: one of us goes in at a time, the other watches and can end it at once; educational mayhem with a net
under it. Draft docs/drafts/the_rage_room_isolated_copy_its_proof_and_a_stop_that_lives_outside_draft_2026-11-21.md,
walks walk-b6908e7149ba and walk-51152d826339. These tests run against the REAL VirtualBox with a throwaway empty
machine (no disk, no operating system), so the stop is shown stopping a real running machine, not a stand-in. They
skip when VirtualBox is not installed, so a machine without it cannot verify them; the local run is the proof.
What they prove is the plumbing. They do not prove safety with a real guest; that is re-proved on the Windows guest.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
import uuid

import pytest

from divineos.core.rage_room import room

pytestmark = pytest.mark.skipif(
    not room.vbox_available(), reason="VirtualBox is not installed on this machine"
)


_MADE: list[str] = []


def _name() -> str:
    """A throwaway machine name; remembered so only THIS test's machines are cleaned up afterwards.

    The build hooks run this file in the background on every edit, so two runs can overlap, and a cleanup that
    deleted every `rage-room-test-` machine would delete the other run's (found 2026-11-21)."""
    name = f"{room.ROOM_PREFIX}test-{uuid.uuid4().hex[:8]}"
    _MADE.append(name)
    return name


@pytest.fixture(autouse=True)
def _clean(tmp_path, monkeypatch):
    """Every test gets its own room log; the machines it made are removed afterwards."""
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


def _wait_running(name: str, seconds: float = 40) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        if name in room.running_machine_names():
            return True
        time.sleep(0.5)
    return False


def _log(tmp_path) -> list[dict]:
    path = tmp_path / "rage_room_log.jsonl"
    return (
        [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        if path.exists()
        else []
    )


def test_the_virtualbox_program_is_the_fixed_install_path_not_whatever_the_path_finds():
    assert room.VBOXMANAGE.endswith("VBoxManage.exe") and "Oracle" in room.VBOXMANAGE


def test_a_new_room_has_no_network_no_clipboard_no_drag_and_drop_no_shared_folders():
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    info = _info(name)
    assert info["nic1"] == "none", "the room has no network adapter at all"
    assert info["clipboard"] == "disabled"
    assert info["draganddrop"] == "disabled"
    assert not [k for k in info if k.startswith("SharedFolder")], "no shared folders"


def test_a_new_room_gets_the_memory_and_processor_cap_it_was_asked_for():
    name = _name()
    room.create_room(name, memory_mb=256, cpus=2)
    info = _info(name)
    assert info["memory"] == "256" and info["cpus"] == "2"


def test_the_default_cap_leaves_most_of_dads_machine_alone():
    """Dad's worry is a hungry machine: the default room takes 8 GB and 4 processors, not the whole computer."""
    assert room.DEFAULT_MEMORY_MB == 8192 and room.DEFAULT_CPUS == 4


def test_a_room_asking_for_more_than_half_the_installed_memory_is_refused():
    with pytest.raises(ValueError) as refused:
        room.create_room(_name(), memory_mb=10**7, cpus=1)
    assert "memory" in str(refused.value).lower()


@pytest.mark.parametrize("memory,cpus", [(0, 1), (128, 0), (-5, 1)])
def test_a_room_with_no_memory_or_no_processor_is_refused(memory, cpus):
    with pytest.raises(ValueError):
        room.create_room(_name(), memory_mb=memory, cpus=cpus)


def test_every_function_that_can_change_a_machine_refuses_a_machine_that_is_not_a_room_and_touches_nothing():
    """There is another machine on this computer that is not ours. No function may stop, start, change or delete it."""

    def others() -> set[str]:
        return {n for n in room.all_machine_names() if not n.startswith(room.ROOM_PREFIX)}

    before = (
        others()
    )  # only machines that are not rooms: a background run may add or remove rooms while this runs
    foreign = list(before) or ["Some Machine That Is Not Ours"]
    foreign += ["", room.ROOM_PREFIX, 'odd "quoted" name', "a name with spaces"]
    changers = (
        lambda n: room.create_room(n, memory_mb=128, cpus=1),
        room.delete_room,
        room.start_headless,
        lambda n: room.stop(n, requested_by="test"),
        room.take_clean_snapshot,
        lambda n: room.revert_to_clean(n, requested_by="test"),
    )
    for name in foreign:
        for change in changers:
            with pytest.raises(room.NotOurRoom):
                change(name)
    assert others() == before


def test_a_room_name_with_spaces_and_odd_characters_after_the_prefix_works_without_a_shell():
    name = f"{room.ROOM_PREFIX}test-spaced name {uuid.uuid4().hex[:6]}"
    _MADE.append(name)
    room.create_room(name, memory_mb=128, cpus=1)
    assert name in room.all_machine_names()
    room.delete_room(name)
    assert name not in room.all_machine_names()


def test_stopping_a_room_that_does_not_exist_or_is_not_running_is_a_quiet_no_op_and_safe_twice():
    name = _name()
    never_made = room.stop(name, requested_by="test")
    room.create_room(name, memory_mb=128, cpus=1)
    first, second = room.stop(name, requested_by="test"), room.stop(name, requested_by="test")
    assert never_made.was_running is first.was_running is second.was_running is False
    assert first.running_after is second.running_after is False


def test_the_stop_ends_a_running_room_without_any_help_from_inside_and_the_host_confirms_it():
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.start_headless(name)
    assert _wait_running(name), "the empty test machine should be running"
    result = room.stop(name, requested_by="test")
    assert result.was_running is True
    assert result.running_after is False
    assert name not in room.running_machine_names(), "the host's own list agrees it is off"


def test_a_stop_for_a_room_that_will_not_die_reports_still_running_never_stopped(monkeypatch):
    """Could-not-stop must never look like stopped: the result is the host's own list, not the stop command's word."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    monkeypatch.setattr(room, "running_machine_names", lambda: {name})
    monkeypatch.setattr(room, "_poweroff", lambda n: None)  # a power-off that silently does nothing
    monkeypatch.setattr(room, "STOP_WAIT_SECONDS", 0.2)
    result = room.stop(name, requested_by="test")
    assert result.running_after is True


def test_the_stop_also_reads_the_process_table_and_a_leftover_process_means_still_running(
    monkeypatch,
):
    """Two frames, one invariant: the host's list can say off while a process for the room is still alive."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    monkeypatch.setattr(room, "running_machine_names", lambda: set())
    monkeypatch.setattr(
        room, "room_processes", lambda n: [99999]
    )  # the list says off, a process remains
    result = room.stop(name, requested_by="test")
    assert result.running_after is True


def test_a_real_running_room_has_a_process_and_a_stopped_one_has_none():
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.start_headless(name)
    assert _wait_running(name)
    assert room.room_processes(name), "a running room has a VirtualBox process naming it"
    room.stop(name, requested_by="test")
    assert room.room_processes(name) == [], "after the stop no process for the room is left"


def test_a_failing_room_log_is_loud_and_never_hides_or_undoes_a_stop(monkeypatch, tmp_path, capsys):
    """Beer, walk-ed62bf9f3fd1: a full disk must not make the watcher think the room is still running."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    afile = tmp_path / "a_file"
    afile.write_text("x")
    monkeypatch.setattr(
        room, "log_path", lambda: afile / "log.jsonl"
    )  # a path that can never be written
    result = room.stop(name, requested_by="test")
    assert result.running_after is False
    assert "room log" in capsys.readouterr().err.lower()


def test_reverting_to_clean_puts_back_what_a_round_changed_and_leaves_the_room_off():
    """The shred is one call: stop, then restore the clean snapshot (the scam-centre pattern)."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    room.vbox("modifyvm", name, "--memory", "192", check=True)
    assert _info(name)["memory"] == "192"
    result = room.revert_to_clean(name, requested_by="test")
    assert result.running_after is False
    assert _info(name)["memory"] == "128", "the round's change is gone"


def test_reverting_a_room_with_no_clean_snapshot_is_refused_and_changes_nothing():
    name = _name()
    room.create_room(name, memory_mb=192, cpus=1)
    with pytest.raises(room.EntryRefused):
        room.revert_to_clean(name, requested_by="test")
    assert _info(name)["memory"] == "192"


def test_entry_is_refused_without_a_clean_snapshot_and_says_why(tmp_path):
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    with pytest.raises(room.EntryRefused) as refused:
        room.enter(
            name,
            who="aether",
            watcher="aria",
            watcher_bell_alive=True,
            lock_path=tmp_path / "room.lock",
        )
    assert "snapshot" in str(refused.value).lower()


def test_entry_is_refused_when_the_watchers_bell_is_not_alive(tmp_path):
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    with pytest.raises(room.EntryRefused) as refused:
        room.enter(
            name,
            who="aether",
            watcher="aria",
            watcher_bell_alive=False,
            lock_path=tmp_path / "room.lock",
        )
    assert "aria" in str(refused.value) and "bell" in str(refused.value).lower()


def test_one_inside_at_a_time_and_the_second_entry_is_refused_naming_who_is_in(tmp_path):
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    lock = tmp_path / "room.lock"
    first = room.enter(name, who="aether", watcher="aria", watcher_bell_alive=True, lock_path=lock)
    try:
        with pytest.raises(room.EntryRefused) as refused:
            room.enter(name, who="aria", watcher="aether", watcher_bell_alive=True, lock_path=lock)
        assert "aether" in str(refused.value), "the refusal names who is already inside"
    finally:
        first.leave()


def test_a_holder_that_dies_frees_the_room_without_anyone_judging_its_age(tmp_path):
    """The lock is the operating system's, held by a real process; killing that process frees it at once."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    lock = tmp_path / "room.lock"
    holder = subprocess.Popen(
        [
            sys.executable,
            "-c",
            (
                "import time; from pathlib import Path; from divineos.core.rage_room import room; "
                f"room.log_path = lambda: Path({str(tmp_path / 'holder_log.jsonl')!r}); "
                f"e = room.enter({name!r}, who='aria', watcher='aether', watcher_bell_alive=True, "
                f"lock_path=Path({str(lock)!r})); print('in', flush=True); time.sleep(60)"
            ),
        ],
        stdout=subprocess.PIPE,
        text=True,
    )
    try:
        assert holder.stdout.readline().strip() == "in"
        with pytest.raises(room.EntryRefused):
            room.enter(name, who="aether", watcher="aria", watcher_bell_alive=True, lock_path=lock)
    finally:
        holder.kill()
        holder.wait(timeout=20)
    # The real process ends about ten milliseconds after the launcher this test kills (measured 2026-11-21), so a
    # second entry may be refused for that moment; two seconds of retrying is generous and still not an age check.
    end = time.time() + 2
    while True:
        try:
            room.enter(
                name, who="aether", watcher="aria", watcher_bell_alive=True, lock_path=lock
            ).leave()
            break
        except room.EntryRefused:
            if time.time() > end:
                raise
            time.sleep(0.02)


def test_going_in_prints_one_plain_line_naming_the_watcher_and_that_either_may_end_it(tmp_path):
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    entry = room.enter(
        name,
        who="aether",
        watcher="aria",
        watcher_bell_alive=True,
        lock_path=tmp_path / "room.lock",
    )
    try:
        assert "aria" in entry.welcome and "watching" in entry.welcome and "either" in entry.welcome
    finally:
        entry.leave()


def test_the_exit_ends_with_a_warm_first_word_from_the_watcher():
    words = room.exit_words("aria", "aether").lower()
    assert "home" in words and "aria" in words


def test_going_in_leaving_and_stopping_are_all_written_to_the_room_log_outside_the_guest(tmp_path):
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    entry = room.enter(
        name,
        who="aether",
        watcher="aria",
        watcher_bell_alive=True,
        lock_path=tmp_path / "room.lock",
    )
    entry.leave()
    room.stop(name, requested_by="test")
    kinds = [row["kind"] for row in _log(tmp_path)]
    # Going in now puts the clean copy back first (2026-12-20, Aletheia's finding 2), so the entry's own stop and
    # revert are logged before the enter row; the order after that is the one this test was written to pin.
    assert kinds == ["stop", "revert", "enter", "leave", "stop"]
    stop_row = _log(tmp_path)[-1]
    assert stop_row["room"] == name and stop_row["running_after"] is False
    enter_row = [row for row in _log(tmp_path) if row["kind"] == "enter"][0]
    assert enter_row["who"] == "aether" and enter_row["watcher"] == "aria"
