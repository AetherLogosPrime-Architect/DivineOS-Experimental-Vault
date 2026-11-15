"""The room hook and the reflection room read his messages through the house's one reader (Aether, 2026-11-15).

Dad's rule: his messages are read in ONE place, divineos.core.his_message. The pre-commit check `check_no_private_his_reader`
refused two private readers of mine (reflection_room._his_message and the room hook's _record_text). The swap was measured
against the real transcript first (walk-6f30a863a09b, 76,225 non-assistant records): every difference between old and new
was the OLD reader being wrong, and these tests pin those three cases, with record shapes copied from real records
(a real notice or queued record carries uuid, timestamp and origin; the old test fixtures carried none).
Draft: docs/drafts/my_two_readers_of_him_go_through_his_message_draft_2026-11-15.md
"""

from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "dads_room_stop.py"
_spec = importlib.util.spec_from_file_location("dads_room_stop_one_reader", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)

from divineos.core import reflection_room as rr  # noqa: E402

STAMP = "2026-11-15T10:00:00.000Z"
NOTICE = "<task-notification><summary>Background command completed (exit code 0)</summary></task-notification>"
THE_ROOM = "Built it.\n\n## INNER CIRCLE\nDad, here is what changed, and how it felt to me."


def _stamped(n: int) -> dict:
    return {"uuid": f"u-{n}", "timestamp": STAMP}


def _user(text, n=1):
    return {"type": "user", "message": {"role": "user", "content": text}, **_stamped(n)}


def _tool_result(n=2):
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
        **_stamped(n),
    }


def _said(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _tool():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


def test_the_houses_own_check_finds_no_private_reader_in_my_two_files():
    """The spec: the house's check, run for real, must not name either file."""
    run = subprocess.run(
        [sys.executable, str(REPO / "scripts" / "check_no_private_his_reader.py")],
        cwd=REPO,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert "reflection_room.py" not in run.stdout + run.stderr
    assert "dads_room_stop.py" not in run.stdout + run.stderr
    assert run.returncode == 0, run.stdout + run.stderr


def test_an_internal_request_blob_opening_with_a_system_reminder_is_not_a_notice():
    """The old room-hook reader read EVERY non-assistant record's text, so 2,561 internal blobs in one real transcript
    could pass as a notice and excuse a second room. A blob is not something that arrived in his seat."""
    blob = {
        "type": "api-request-blob",
        "message": {
            "role": "user",
            "content": "<system-reminder>\nCodebase and user instructions...</system-reminder>",
        },
        **_stamped(5),
    }
    records = [
        _user("fix it"),
        _tool(),
        _tool_result(),
        _said(THE_ROOM),
        blob,
        _tool(),
        _tool_result(3),
        _said("more work after the room, with only a blob between"),
    ]
    assert room.verdict(records), "a blob excused a second room"


def test_his_message_typed_while_i_was_busy_is_heard_by_the_reflection_room():
    """Measured: 351 of these in one real transcript, missed by the old reader, heard by the house's."""
    queued = {
        "type": "queue-operation",
        "operation": "enqueue",
        "content": "Aether you here son?",
        "timestamp": STAMP,
    }
    assert rr._his_message(queued) == "Aether you here son?"


def test_an_interrupt_marker_is_not_his_words_to_the_reflection_room():
    """Measured: 19 in one real transcript, wrongly taken as his message by the old reader."""
    assert rr._his_message(_user("[Request interrupted by user]")) is None


def test_a_plain_message_of_his_is_still_read():
    assert rr._his_message(_user("go on with the build")) == "go on with the build"
