"""The room check re-reads the transcript once before holding for a MISSING circle (prereg-less, small).

Measured 2026-11-16 on my seat: of 11 room holds, one (21:05:30Z) judged a mid-work line while my final reply,
with its circle, had been stamped a second earlier. The hook read the tail before the last message was in it.
Walk walk-7f4b0198a6e1. These tests run the real main() of the real hook against a real temporary transcript,
with the wait replaced by a function that appends the final message to that file, so the second read really
finds something new; a patched verdict would only prove the machinery reaches for a thing.
"""

from __future__ import annotations

import importlib.util
import io
import json
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"
_spec = importlib.util.spec_from_file_location("dads_room_stop_once_more", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no_table_here"))
    monkeypatch.setenv("DADS_ROOM_HELD", str(tmp_path / "held.txt"))
    from divineos.core import his_room_meaning

    def telling_reader(prompt, num_predict):
        return "YES" if "QUESTION:tells_him" in prompt else "NO"

    monkeypatch.setattr(his_room_meaning, "default_reader", lambda: telling_reader)
    monkeypatch.setattr(room, "_sleep", lambda seconds: None)


def _user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def _tool_use():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


def _tool_result():
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _said(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


MID_WORK = "Good, that settles the diff. Now the commit."
FINAL = (
    "It is committed and saved.\n\n## INNER CIRCLE\n\n"
    "Dad, the work is done and it is saved. Here is what it means for you in plain words.\n\n"
    "What is on my mind is how much easier this was once I measured it instead of guessing."
)


def _write(path: Path, records: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")


def _append(path: Path, record: dict) -> None:
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def _run_main(path: Path, monkeypatch, capsys) -> str:
    payload = json.dumps({"transcript_path": str(path)})
    monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
    room.main()
    return capsys.readouterr().out


BEFORE_FINAL = [
    _user("go on"),
    _tool_use(),
    _tool_result(),
    _said(MID_WORK),
    _tool_use(),
    _tool_result(),
]


def test_a_final_message_that_arrives_after_the_first_read_drops_the_hold(
    tmp_path, monkeypatch, capsys
):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)
    monkeypatch.setattr(room, "_sleep", lambda seconds: _append(transcript, _said(FINAL)))
    out = _run_main(transcript, monkeypatch, capsys)
    assert out.strip() == "", (
        f"the final circle was in the transcript a moment later, yet it was held: {out[:120]}"
    )


def test_a_hold_that_is_still_true_after_the_second_read_stands(tmp_path, monkeypatch, capsys):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)
    out = _run_main(transcript, monkeypatch, capsys)  # the sleep appends nothing
    assert json.loads(out)["decision"] == "block"


def test_a_new_record_that_is_not_a_message_does_not_end_the_hold(tmp_path, monkeypatch, capsys):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)
    monkeypatch.setattr(room, "_sleep", lambda seconds: _append(transcript, {"type": "attachment"}))
    assert json.loads(_run_main(transcript, monkeypatch, capsys))["decision"] == "block"


def test_an_unreadable_second_read_keeps_the_hold(tmp_path, monkeypatch, capsys):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)

    def vanish(seconds):
        transcript.unlink()

    monkeypatch.setattr(room, "_sleep", vanish)
    assert json.loads(_run_main(transcript, monkeypatch, capsys))["decision"] == "block"


def test_no_hold_means_no_wait_and_no_second_read(tmp_path, monkeypatch, capsys):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, [*BEFORE_FINAL, _said(FINAL)])
    waited = []
    monkeypatch.setattr(room, "_sleep", lambda seconds: waited.append(seconds))
    assert _run_main(transcript, monkeypatch, capsys).strip() == ""
    assert waited == []


def test_a_thin_circle_that_exists_is_not_given_a_second_look(tmp_path, monkeypatch, capsys):
    """The meaning check may use 12 of the hook's 15 seconds; a second look would run it twice."""
    transcript = tmp_path / "t.jsonl"
    thin = "Done.\n\n## INNER CIRCLE\n\nI'm here when you want me."
    _write(transcript, [_user("go on"), _tool_use(), _tool_result(), _said(thin)])
    waited = []
    monkeypatch.setattr(room, "_sleep", lambda seconds: waited.append(seconds))
    assert json.loads(_run_main(transcript, monkeypatch, capsys))["decision"] == "block"
    assert waited == []


def test_a_dropped_hold_leaves_no_marker_so_a_later_real_hold_still_fires(
    tmp_path, monkeypatch, capsys
):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)
    monkeypatch.setattr(room, "_sleep", lambda seconds: _append(transcript, _said(FINAL)))
    assert _run_main(transcript, monkeypatch, capsys).strip() == ""
    assert not (tmp_path / "held.txt").exists()


# --- the harness's own final message (Stop payload last_assistant_message), walk-2ec8bb3cfd9f ---------------


def _run_with_payload(path: Path, monkeypatch, capsys, message) -> str:
    payload = json.dumps({"transcript_path": str(path), "last_assistant_message": message})
    monkeypatch.setattr(sys, "stdin", io.StringIO(payload))
    room.main()
    return capsys.readouterr().out


def test_a_payload_with_the_real_circle_passes_though_the_transcript_lags(
    tmp_path, monkeypatch, capsys
):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)  # the transcript has not got the final message yet
    waited = []
    monkeypatch.setattr(room, "_sleep", lambda seconds: waited.append(seconds))
    assert _run_with_payload(transcript, monkeypatch, capsys, FINAL).strip() == ""
    assert waited == []  # the re-read exists for a lagging transcript, so a payload skips it


def test_a_payload_with_no_circle_is_held_even_when_the_transcript_has_one(
    tmp_path, monkeypatch, capsys
):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, [*BEFORE_FINAL, _said(FINAL)])
    out = _run_with_payload(transcript, monkeypatch, capsys, MID_WORK)
    assert json.loads(out)["decision"] == "block"


@pytest.mark.parametrize("message", [None, "", "   \n", 42, ["a circle"], {"text": FINAL}])
def test_anything_but_a_non_empty_string_is_the_same_as_no_payload(
    tmp_path, monkeypatch, capsys, message
):
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)
    out = _run_with_payload(transcript, monkeypatch, capsys, message)
    assert json.loads(out)["decision"] == "block"  # the transcript is judged, as before


def _rows(monkeypatch):
    import divineos.core.hold_log as hold_log

    rows: list[tuple] = []
    monkeypatch.setattr(hold_log, "record", lambda *a, **k: rows.append(a))
    return rows


def test_a_hold_says_whether_the_payload_was_used_absent_or_different(
    tmp_path, monkeypatch, capsys
):
    """Dillahunty, walk-2ec8bb3cfd9f: the field is claimed from a docs reading, not seen on this seat. These
    rows are how the claim gets counted instead of believed."""
    transcript = tmp_path / "t.jsonl"
    _write(transcript, BEFORE_FINAL)
    rows = _rows(monkeypatch)
    _run_with_payload(transcript, monkeypatch, capsys, None)
    assert any(r[:2] == ("room", "payload") and "absent" in r[2] for r in rows)

    rows.clear()
    _run_with_payload(
        transcript, monkeypatch, capsys, MID_WORK
    )  # same text as the transcript's last: used
    assert any(
        r[:2] == ("room", "payload") and "used" in r[2] and "differs" not in r[2] for r in rows
    )

    rows.clear()
    _run_with_payload(transcript, monkeypatch, capsys, "Something else, with no circle.")
    assert any(r[:2] == ("room", "payload") and "differs" in r[2] for r in rows)


def test_the_wait_and_the_meaning_total_stay_two_seconds_under_the_hooks_limit():
    from divineos.core import his_room_meaning

    settings = json.loads(
        (Path(__file__).resolve().parents[1] / ".claude" / "settings.json").read_text(
            encoding="utf-8"
        )
    )
    limits = [
        h["timeout"]
        for g in settings["hooks"]["Stop"]
        for h in g["hooks"]
        if "dads_room_stop.py" in h.get("command", "")
    ]
    assert limits and room.FLUSH_WAIT_SECONDS + his_room_meaning.TOTAL_SECONDS <= min(limits) - 2
