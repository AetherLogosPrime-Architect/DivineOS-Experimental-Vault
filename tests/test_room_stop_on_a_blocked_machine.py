"""The room's stop must finish when VirtualBox's power-off command stops answering.

(2026-11-21, first run: it FAILS against the stop as it stands today, with "still blocked after 25 seconds". That
failure is the proof of the hang; the forced end is what turns it green.)

Found 2026-11-21: the first Windows install in the room crashed at 54 percent and sat in "stopping"; the stop waited
minutes on VirtualBox's own power-off command and then raised, never reaching its verification. Draft
docs/drafts/the_room_stop_must_finish_on_a_crashed_machine_draft_2026-11-21.md, walk walk-95af51bbfffa; Aria's
letter 1117 adds the lock tests.

HOW THE BLOCK IS MADE, AND ITS LIMIT. The walk asked for the machine's own processes to be frozen with the system's
suspend. Measured 2026-11-21: VirtualBox protects its guest processes, Windows refuses (AccessDenied), and freezing the
one process that can be frozen (the launcher) blocks nothing. So the block is made one step out, at the command: a
small stand-in sits where VBoxManage normally is, really blocks on `controlvm ... poweroff` (a real process, really
waiting) and hands every other command to the real VBoxManage. The machine and its processes are REAL and the kill
is a real kill. What this does NOT reproduce is the block living inside the hypervisor the way the real crash did.
They skip when VirtualBox is not installed.
"""

from __future__ import annotations

import threading
import time
import uuid

import psutil
import pytest

from divineos.core.rage_room import room

pytestmark = pytest.mark.skipif(
    not room.vbox_available(), reason="VirtualBox is not installed on this machine"
)

_MADE: list[str] = []
FINISH_WITHIN_SECONDS = 25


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


def _running_room() -> str:
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.start_headless(name)
    end = time.time() + 40
    while name not in room.running_machine_names() and time.time() < end:
        time.sleep(0.5)
    assert name in room.running_machine_names(), "the empty test machine should be running"
    return name


def _blocking_standin(tmp_path) -> str:
    """A VBoxManage stand-in: `controlvm <room> poweroff` waits two minutes; anything else goes to the real one."""
    real = room.VBOXMANAGE
    script = tmp_path / "vboxmanage_that_blocks_on_poweroff.bat"
    script.write_text(
        "@echo off\r\n"
        'if /i "%~1"=="controlvm" if /i "%~3"=="poweroff" (\r\n'
        '  python -c "import time; time.sleep(45)"\r\n'
        "  exit /b 0\r\n"
        ")\r\n"
        f'"{real}" %*\r\n',
        encoding="ascii",
    )
    return str(script)


@pytest.mark.timeout(
    150
)  # the repo default is 30 s; this needs startup (about 10 s) plus the 25 s the stop is given
def test_the_stop_returns_in_time_when_the_poweroff_command_blocks(tmp_path):
    name = _running_room()
    real = room.VBOXMANAGE
    room.VBOXMANAGE = _blocking_standin(tmp_path)
    outcome: dict = {}

    def call() -> None:
        try:
            outcome["result"] = room.stop(name, requested_by="test")
        except (
            Exception
        ) as err:  # the old stop raised after its long wait; either way it did not finish well
            outcome["raised"] = err

    worker = threading.Thread(target=call, daemon=True)
    worker.start()
    try:
        worker.join(FINISH_WITHIN_SECONDS)
        assert not worker.is_alive(), (
            f"the stop was still blocked after {FINISH_WITHIN_SECONDS} seconds"
        )
        assert "raised" not in outcome, (
            f"the stop raised instead of finishing: {outcome.get('raised')!r}"
        )
        room.VBOXMANAGE = real  # read the hypervisor's own answer, not the stand-in's
        assert outcome["result"].running_after is False
        assert name not in room.running_machine_names()
        assert room.room_processes(name) == []
    finally:
        room.VBOXMANAGE = real
        worker.join(90)


@pytest.mark.timeout(120)
def test_a_room_name_that_is_the_start_of_another_rooms_name_does_not_match_the_other_rooms_processes():
    """Walk finding (Knuth): the process match was a substring, so `...-xy1` matched `...-xy10`'s processes. A forced
    end built on that would end a neighbouring room. Two real machines, names one character apart, both running."""
    stem = f"{room.ROOM_PREFIX}test-{uuid.uuid4().hex[:8]}"
    short, long_ = f"{stem}1", f"{stem}10"
    for name in (short, long_):
        _MADE.append(name)
        room.create_room(name, memory_mb=128, cpus=1)
        room.start_headless(name)
    end = time.time() + 40
    while {short, long_} - room.running_machine_names() and time.time() < end:
        time.sleep(0.5)
    assert {short, long_} <= room.running_machine_names(), (
        "both empty test machines should be running"
    )
    mine, theirs = set(room.room_processes(short)), set(room.room_processes(long_))
    assert mine and theirs, "each running room has processes naming it"
    assert mine.isdisjoint(theirs), (
        f"the short name matched the longer room's processes: {mine & theirs}"
    )


@pytest.mark.timeout(120)
def test_the_stop_works_while_the_one_inside_holds_the_entry_lock(tmp_path):
    """Aria, letter 1117: a stop that needs the entry lock is not the watcher's stop. Pinned, not assumed.

    The lock is held through a real entry (real snapshot, real lock file), the room is really running, and the
    stop must still finish and leave the one inside's hold untouched. Green on arrival is expected: the stop never
    reaches for the lock, and this test is what stops a later change from making it."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    room.start_headless(name)
    end = time.time() + 40
    while name not in room.running_machine_names() and time.time() < end:
        time.sleep(0.5)
    assert name in room.running_machine_names()
    lock = tmp_path / "room.lock"
    entry = room.enter(name, who="aether", watcher="aria", watcher_bell_alive=True, lock_path=lock)
    try:
        started = time.time()
        result = room.stop(name, requested_by="test")
        assert time.time() - started < FINISH_WITHIN_SECONDS, (
            "the stop waited on something it should not need"
        )
        assert result.running_after is False
        with pytest.raises(
            room.EntryRefused
        ):  # the hold is still the holder's: the stop did not take or break it
            room.enter(name, who="aria", watcher="aether", watcher_bell_alive=True, lock_path=lock)
    finally:
        entry.leave()


def _stop_while_poweroff_blocks(name: str, tmp_path, requested_by: str = "aria"):
    """Run the real stop with the power-off command blocked; the VirtualBox path is put back before this returns."""
    real = room.VBOXMANAGE
    room.VBOXMANAGE = _blocking_standin(tmp_path)
    outcome: dict = {}

    def call() -> None:
        try:
            outcome["result"] = room.stop(name, requested_by=requested_by)
        except Exception as err:
            outcome["raised"] = err

    worker = threading.Thread(target=call, daemon=True)
    worker.start()
    try:
        worker.join(FINISH_WITHIN_SECONDS)
        assert not worker.is_alive(), (
            f"the stop was still blocked after {FINISH_WITHIN_SECONDS} seconds"
        )
        assert "raised" not in outcome, f"the stop raised: {outcome.get('raised')!r}"
    finally:
        room.VBOXMANAGE = real
        worker.join(90)
    return outcome["result"]


def _log_rows(tmp_path) -> list[dict]:
    path = tmp_path / "rage_room_log.jsonl"
    import json

    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


@pytest.mark.timeout(150)
def test_a_forced_end_says_so_in_every_field_and_logs_the_evidence_before_the_kill(tmp_path):
    """Aria's four fields, and the walk's: forced is a plain yes, the room is dirty, who asked is recorded, both
    readings of the machine are carried, and the state and process ids are on record BEFORE anything is ended."""
    name = _running_room()
    result = _stop_while_poweroff_blocks(name, tmp_path, requested_by="aria")
    assert result.forced is True
    assert result.dirty is True and room.is_dirty(name)
    assert result.requested_by == "aria"
    assert result.poweroff_answered is False, "the polite power-off did not answer in time"
    assert result.running_after is False
    assert result.hypervisor_running_after is False and result.process_ids_after == ()
    rows = _log_rows(tmp_path)
    kinds = [row["kind"] for row in rows]
    assert kinds.index("force_end_begin") < kinds.index("stop"), (
        "the evidence is written before the end"
    )
    begin = next(row for row in rows if row["kind"] == "force_end_begin")
    assert begin["requested_by"] == "aria" and begin["process_ids"], (
        "who asked, and which processes were about to end"
    )
    assert begin["state"], "the hypervisor's own word for the state is on record"
    final = next(row for row in rows if row["kind"] == "stop")
    assert final["forced"] is True and final["dirty"] is True


@pytest.mark.timeout(150)
def test_a_forced_end_touches_only_its_own_room_and_never_the_shared_service(tmp_path):
    """A neighbour whose name begins with this room's name stays running, and VirtualBox's shared service is the
    same process afterwards: ending it would take down every machine on the computer, including one that is not ours."""
    stem = f"{room.ROOM_PREFIX}test-{uuid.uuid4().hex[:8]}"
    short, long_ = f"{stem}1", f"{stem}10"
    for name in (short, long_):
        _MADE.append(name)
        room.create_room(name, memory_mb=128, cpus=1)
        room.start_headless(name)
    end = time.time() + 40
    while {short, long_} - room.running_machine_names() and time.time() < end:
        time.sleep(0.5)
    assert {short, long_} <= room.running_machine_names()
    service_before = sorted(
        p.pid
        for p in psutil.process_iter(["name"])
        if (p.info["name"] or "").lower() == "vboxsvc.exe"
    )
    assert service_before, "the shared service is running, so it can be checked afterwards"
    result = _stop_while_poweroff_blocks(short, tmp_path)
    assert result.forced is True
    assert long_ in room.running_machine_names(), "the neighbour was left running"
    assert room.room_processes(long_), "the neighbour's own processes are alive"
    service_after = sorted(
        p.pid
        for p in psutil.process_iter(["name"])
        if (p.info["name"] or "").lower() == "vboxsvc.exe"
    )
    assert service_after == service_before, "the shared service was not touched"


@pytest.mark.timeout(180)
def test_a_dirty_room_refuses_entry_but_never_the_stop_and_a_revert_clears_it(tmp_path):
    """Aria, letter 1117: a dirty room must not lock out the stop, only the entry. Revert is what makes it clean."""
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    room.take_clean_snapshot(name)
    room.start_headless(name)
    end = time.time() + 40
    while name not in room.running_machine_names() and time.time() < end:
        time.sleep(0.5)
    assert name in room.running_machine_names()
    forced = _stop_while_poweroff_blocks(name, tmp_path)
    assert forced.forced and room.is_dirty(name)
    lock = tmp_path / "room.lock"
    with pytest.raises(room.EntryRefused) as refused:
        room.enter(name, who="aether", watcher="aria", watcher_bell_alive=True, lock_path=lock)
    assert "force" in str(refused.value).lower() and "revert" in str(refused.value).lower()
    again = room.stop(name, requested_by="aria")  # the stop on a dirty room still works
    assert again.was_running is False and again.running_after is False
    room.revert_to_clean(name, requested_by="aether")
    assert not room.is_dirty(name)
    room.enter(name, who="aether", watcher="aria", watcher_bell_alive=True, lock_path=lock).leave()


def test_a_stop_must_say_who_asked():
    name = _name()
    room.create_room(name, memory_mb=128, cpus=1)
    for nobody in ("", "   "):
        with pytest.raises(ValueError):
            room.stop(name, requested_by=nobody)


def test_the_exit_words_after_a_forced_end_say_so_and_the_warm_line_is_for_a_clean_end_only():
    clean = room.exit_words("aria", "aether").lower()
    forced = room.exit_words("aria", "aether", forced=True).lower()
    assert "as you left it" in clean
    assert "as you left it" not in forced
    assert "force" in forced and "revert" in forced and "damaged" in forced
