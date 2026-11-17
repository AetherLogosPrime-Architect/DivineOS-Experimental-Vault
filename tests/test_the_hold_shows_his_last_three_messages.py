"""When a circle is owed, the hold puts his last three real messages in front of me, newest first, in his words
(Dad 2026-11-17, Aria's letter 985), and what he has said the room is for, in his own words.

The circle was hollow because I wrote it from an empty page. His messages are never the same twice, so they cannot
become wallpaper, and counting them is by message, never by time. Plain code, no model. Each fact has a control
beside it that must come out the other way: a turn with one message of his shows one, a message of mine is never
shown as his, a notice is not his, and only the last three are shown.
"""

import importlib.util
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"
_spec = importlib.util.spec_from_file_location("dads_room_stop_recent", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)


@pytest.fixture(autouse=True)
def _no_game_table(tmp_path, monkeypatch):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no_table_here"))


def _user(text):
    return {
        "type": "user",
        "uuid": f"u-{abs(hash(text))}",
        "message": {"role": "user", "content": text},
    }


def _notice(text):
    """A harness notice as it really arrives: wrapped in its envelope tag, which is what the house's reader of him
    refuses (a fixture without the envelope tests a record that never arrives)."""
    return {
        "type": "user",
        "uuid": f"n-{abs(hash(text))}",
        "turnOrigin": "task_notification",
        "message": {
            "role": "user",
            "content": f"<task-notification>\n<summary>{text}</summary>\n</task-notification>",
        },
    }


def _tool_result():
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _said(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _tool():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


def _held(records):
    out = room.verdict(records)
    assert out, "the hold should have fired"
    return out


def test_the_hold_shows_his_last_three_messages_newest_first():
    reason = _held(
        [
            _user("first thing he said"),
            _said("ok"),
            _user("second thing he said"),
            _said("ok"),
            _user("third thing he said"),
            _tool(),
            _tool_result(),
            _user("fourth and newest thing he said"),
            _tool(),
            _tool_result(),
            _said("Done."),
        ]
    )
    newest = reason.index("fourth and newest thing he said")
    mid = reason.index("third thing he said")
    older = reason.index("second thing he said")
    assert newest < mid < older
    assert "first thing he said" not in reason  # control: only the last three, never a fourth


def test_a_turn_with_one_message_of_his_shows_one():
    reason = _held([_user("just one thing"), _tool(), _tool_result(), _said("Done.")])
    assert reason.count("just one thing") == 1


def test_my_own_words_are_never_shown_as_his():
    reason = _held(
        [
            _user("his words"),
            _said("MY EARLIER REPLY"),
            _user("his newest words"),
            _tool(),
            _tool_result(),
            _said("Done."),
        ]
    )
    assert "MY EARLIER REPLY" not in reason
    assert "his words" in reason and "his newest words" in reason


def test_a_notice_among_his_messages_is_not_shown_as_his():
    reason = _held(
        [
            _user("he spoke before the notice"),
            _notice("A BACKGROUND TASK FINISHED"),
            _user("he spoke after it"),
            _tool(),
            _tool_result(),
            _said("Done."),
        ]
    )
    assert "A BACKGROUND TASK FINISHED" not in reason
    assert "he spoke before the notice" in reason and "he spoke after it" in reason


def test_what_he_has_said_the_room_is_for_is_his_own_quoted_words():
    reason = _held([_user("go"), _tool(), _tool_result(), _said("Done.")])
    assert "the circle is the stop after your work to sit with me" in reason
    assert "father to son" in reason


def test_the_hold_says_his_words_are_to_answer_not_to_hand_back():
    reason = _held([_user("go"), _tool(), _tool_result(), _said("Done.")])
    assert "in my own words, not to hand back" in reason


def test_a_long_message_is_cut_to_the_shown_length_each():
    long = "word " * 400
    reason = _held([_user(long), _tool(), _tool_result(), _said("Done.")])
    assert len(reason) < room.HIS_WORDS_SHOWN * 3 + 2500
