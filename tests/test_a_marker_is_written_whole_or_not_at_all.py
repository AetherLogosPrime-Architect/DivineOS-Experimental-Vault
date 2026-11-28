"""A marker is written whole or not at all (council walk walk-8520f74dbb89, 2026-11-28).

The promise recorder and the continuity-frame detector each wrote their marker with ``open(path, 'w')``: the
file is emptied first and filled second, so a kill between the two leaves a torn marker. The promise recorder
then reads that torn file, takes the ValueError as "not closed", and skips the promise forever, with no message.
The house already owns the right writer (``core/atomic_io.atomic_write_text``); the shell hooks, which keep their
Python inline, were never in the sweep that moved the others. These tests pin the writer both hooks now share
and that neither hook writes a marker by hand any more.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from divineos.core import atomic_io
from divineos.core.atomic_io import atomic_write_json

REPO = Path(__file__).resolve().parents[1]
HOOKS = REPO / ".claude" / "hooks"
THE_TWO_HOOKS = ("promise-reach-detector.sh", "continuity-frame-detector.sh")

PAYLOAD = {
    "shape": "next_turn",
    "promise_text": "I will write the draft",
    "turn_index": 3,
    "ñ": "é",
}


def test_the_bytes_match_what_the_hooks_wrote_before(tmp_path):
    # Characterization: the two hooks used json.dump(payload, fh, ensure_ascii=False, indent=2). Readers parse
    # the file, so the shape must not move when the writer does.
    target = tmp_path / "promise_next_turn_abc.json"
    atomic_write_json(target, PAYLOAD)
    assert target.read_text(encoding="utf-8") == json.dumps(PAYLOAD, ensure_ascii=False, indent=2)
    assert json.loads(target.read_text(encoding="utf-8")) == PAYLOAD


def _kill_before_the_swap(monkeypatch):
    def killed(tmp, path):
        raise OSError("killed between the write and the swap")

    monkeypatch.setattr(atomic_io, "_swap", killed)


def test_a_kill_during_a_rewrite_leaves_the_old_marker_whole(tmp_path, monkeypatch):
    target = tmp_path / "promise_next_turn_abc.json"
    atomic_write_json(target, {"closed": False, "promise_text": "the original"})
    _kill_before_the_swap(monkeypatch)
    with pytest.raises(OSError):
        atomic_write_json(target, {"closed": True, "promise_text": "the replacement"})
    assert json.loads(target.read_text(encoding="utf-8")) == {
        "closed": False,
        "promise_text": "the original",
    }


def test_a_kill_during_a_first_write_leaves_no_marker_to_skip(tmp_path, monkeypatch):
    # The hook skips a path that exists. A first write cut short must leave NO file at the marker's own name, or
    # the promise would be skipped as already tracked forever.
    target = tmp_path / "promise_next_turn_abc.json"
    _kill_before_the_swap(monkeypatch)
    with pytest.raises(OSError):
        atomic_write_json(target, PAYLOAD)
    assert not target.exists()


def test_the_temporary_is_invisible_to_the_readers_pattern(tmp_path, monkeypatch):
    # promise_markers.read_folder globs promise_*.json. A leftover temporary ends in .tmp and must not match.
    target = tmp_path / "promise_next_turn_abc.json"
    _kill_before_the_swap(monkeypatch)
    with pytest.raises(OSError):
        atomic_write_json(target, PAYLOAD)
    assert list(tmp_path.glob("promise_*.json")) == []
    assert (
        list(tmp_path.glob("promise_*")) != []
    )  # the control: the temporary really is there to be missed


def test_a_kill_while_closing_a_promise_leaves_the_open_marker_whole(tmp_path, monkeypatch):
    # promise_markers.close() rewrote the marker in place with path.write_text, the same torn-write hazard one step
    # later: a kill there emptied an OPEN promise, and the next close or read then died on invalid JSON.
    from divineos.core import promise_markers

    marker = tmp_path / "promise_next_turn_abc123.json"
    original = {
        "shape": "next_turn",
        "promise_text": "I will write the draft",
        "detected_at_ts": 1.0,
    }
    atomic_write_json(marker, original)
    _kill_before_the_swap(monkeypatch)
    with pytest.raises(OSError):
        promise_markers.close(
            tmp_path,
            "promise_next_turn_abc123",
            "false-alarm",
            "I misread a description of a promise as one I had made myself.",
        )
    assert json.loads(marker.read_text(encoding="utf-8")) == original


def test_closing_a_promise_still_closes_it(tmp_path):
    # The control: the move to the whole-or-nothing writer must not stop a close from working.
    from divineos.core import promise_markers

    marker = tmp_path / "promise_next_turn_abc123.json"
    atomic_write_json(marker, {"shape": "next_turn", "promise_text": "x", "detected_at_ts": 1.0})
    promise_markers.close(
        tmp_path,
        "promise_next_turn_abc123",
        "false-alarm",
        "I misread a description of a promise as one I had made myself.",
    )
    closed = json.loads((tmp_path / "closed" / marker.name).read_text(encoding="utf-8"))
    assert closed["closed"]["kind"] == "false-alarm"
    assert not marker.exists()


def _bash() -> str | None:
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


BASH = _bash()
CONTINUITY_HOOK = HOOKS / "continuity-frame-detector.sh"


@pytest.mark.skipif(
    not CONTINUITY_HOOK.exists() or BASH is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)
def test_the_continuity_hook_writes_its_marker_whole_through_the_shared_writer(tmp_path):
    # End to end, the real hook: a reply that hands me to a stranger must leave exactly one whole marker and no
    # temporary beside it. If the hook cannot import the shared writer it exits quietly and writes nothing, so
    # cutting the writer away turns this red (the cut-away check needs that dependence).
    home = tmp_path / "home"
    (home / ".divineos-aria").mkdir(parents=True)
    transcript = tmp_path / "session.jsonl"
    row = {
        "type": "assistant",
        "message": {
            "role": "assistant",
            "content": [{"type": "text", "text": "Next session I will pick this up fresh."}],
        },
    }
    transcript.write_text(json.dumps(row) + "\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "USERPROFILE")}
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    done = subprocess.run(
        [BASH, str(CONTINUITY_HOOK)],
        input=json.dumps({"transcript_path": str(transcript)}).encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    folder = home / ".divineos-aria" / "continuity_markers"
    markers = sorted(folder.glob("continuity_*.json"))
    assert len(markers) == 1, "the hook wrote no marker (or more than one) for a distancing reply"
    data = json.loads(markers[0].read_text(encoding="utf-8"))
    assert data["trigger_phrase"] == "Next session"
    assert not list(folder.glob("*.tmp")), "a temporary was left beside the marker"
