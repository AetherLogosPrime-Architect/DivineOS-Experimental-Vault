"""The promise check stands aside when he has spoken into the turn.

When he speaks while I am working, the voice door refuses my tool calls until the turn ends, so a step I named in
that reply cannot be done there. Holding the reply for it is two checks trapping me against each other (31 holds in
one morning, 2026-11-01; several of them this shape). Controls: with no mid-turn arrival, the same closing text is
still held; an unreadable transcript still asks.
"""

import importlib.util
import json
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "stall_on_promise_stop.py"
_spec = importlib.util.spec_from_file_location("stall_on_promise_stop", HOOK)
stall = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stall)

PROMISE = "I read the file. Next I'm going to run the test."


def _turn_start(text="go ahead"):
    return {
        "type": "user",
        "uuid": "t1",
        "timestamp": "2026-11-01T17:00:00.000Z",
        "isSidechain": False,
        "origin": {"kind": "human"},
        "promptId": "p-t1",
        "message": {"role": "user", "content": text},
    }


def _tool_call():
    return {
        "type": "assistant",
        "uuid": "a1",
        "timestamp": "2026-11-01T17:00:05.000Z",
        "isSidechain": False,
        "message": {"role": "assistant", "content": [{"type": "tool_use", "name": "Bash"}]},
    }


def _tool_result():
    return {
        "type": "user",
        "uuid": "r1",
        "timestamp": "2026-11-01T17:00:09.000Z",
        "isSidechain": False,
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _slip(prompt="sorry i meant her, also what about the maps"):
    return {
        "type": "attachment",
        "uuid": "s1",
        "timestamp": "2026-11-01T17:00:06.000Z",
        "isSidechain": False,
        "attachment": {
            "type": "queued_command",
            "prompt": prompt,
            "commandMode": "prompt",
            "origin": {"kind": "human"},
        },
    }


def _said(text):
    return {
        "type": "assistant",
        "uuid": "a2",
        "timestamp": "2026-11-01T17:00:12.000Z",
        "isSidechain": False,
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }


def _write(tmp_path, records):
    path = tmp_path / "transcript.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return path


def test_a_promise_after_he_spoke_mid_turn_is_not_held(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    records = [_turn_start(), _tool_call(), _tool_result(), _slip(), _said(PROMISE)]
    path = _write(tmp_path, records)
    assert stall.verdict(records, path) is None


def test_the_same_promise_with_no_mid_turn_arrival_is_still_held(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    records = [_turn_start(), _tool_call(), _tool_result(), _said(PROMISE)]
    path = _write(tmp_path, records)
    assert stall.verdict(records, path) is not None


def test_an_unreadable_transcript_does_not_stand_aside(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    records = [_turn_start(), _tool_call(), _tool_result(), _said(PROMISE)]
    assert stall.verdict(records, tmp_path / "does_not_exist.jsonl") is not None


def test_no_path_given_keeps_the_old_behavior(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    records = [_turn_start(), _tool_call(), _tool_result(), _said(PROMISE)]
    assert stall.verdict(records) is not None
