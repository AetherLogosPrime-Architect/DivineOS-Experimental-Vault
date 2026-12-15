"""The build door's bypass asks him first, and only his answer after the ask can carry it. Plugged in, 2026-12-14.

Dad, 6:42 PM: his words can open a bypass, that is the point of it, but I ask him first and he gives permission;
I never bypass unasked unless it is an emergency and I cannot reach him. His open ask #2 says it plainly: never use
his words as a key to unlock a gate. `core/bypass_ask.py` made the order a record (written, 16 tests, no caller);
this is the caller. `work-item ask-bypass` records the ask and prints the question for him, and `work-item bypass`
now needs either that ask plus his words from a message that arrived after it, or an `--emergency` that is counted.

Walk walk-3bb45472249c, pinned here:
- Taleb: the quiet reason-only road and the name-detector are removed, not stricter-checked beside the new rule.
- Norman: both door texts teach the ask command, so the old command is not run from habit.
- Hofstadter: the escape must stay reachable when the door is shut, so `ask-bypass` is part of the escape.
- Knuth: no ask, unreadable ask, second ask, spent ask, short emergency, both words and emergency at once, an item
  the door knows but whose folder was never made.
- Breaker: a later message of his that is not a yes still passes (said, and stored beside the ask); the emergency
  flag is the other cheap road, so it is counted and shown as a number.
"""

from __future__ import annotations

import json
import sqlite3
import time
from datetime import datetime, timezone

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import bypass_ask as ask
from divineos.core import reach_check
from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

_WHY = (
    "the door refuses an edit that repairs the door itself and I cannot get past it any other way"
)
_ANSWER = "yes you may use the bypass for that repair on the door"
_EARLIER = "write the note and then move my folder to the archives please"
_EMERGENCY = "the door is jammed shut and refuses its own repair and he is not answering at all"


def _transcript(tmp_path, turns):
    path = tmp_path / "session.jsonl"
    lines = []
    for n, (when, text) in enumerate(turns):
        stamp = datetime.fromtimestamp(when, tz=timezone.utc).isoformat().replace("+00:00", "Z")
        lines.append(
            json.dumps(
                {
                    "type": "user",
                    "userType": "external",
                    "uuid": f"u{n}",
                    "timestamp": stamp,
                    "message": {"role": "user", "content": text},
                }
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


@pytest.fixture
def item(monkeypatch, tmp_path):
    monkeypatch.setattr(doorman, "_get_db_path", lambda: tmp_path / "work_items.db")
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(ask, "divineos_home", lambda: tmp_path)
    item_id = doorman.open_item(trigger="tests")
    marks.open_item(item_id)
    return item_id


def _use_transcript(monkeypatch, path):
    monkeypatch.setattr(reach_check, "_active_transcript_including_worktrees", lambda: path)


def _work_item(*args):
    return CliRunner().invoke(cli, ["work-item", *args])


def _rows(tmp_path):
    conn = sqlite3.connect(str(tmp_path / "work_items.db"))
    try:
        return conn.execute("SELECT item_id, reason, his_words FROM work_item_bypasses").fetchall()
    finally:
        conn.close()


def test_the_ask_command_records_the_ask_and_prints_the_question_and_bypasses_nothing(item):
    result = _work_item("ask-bypass", item, "--why", _WHY)
    assert result.exit_code == 0, result.output
    assert "May I use the bypass?" in result.output
    assert "nothing is bypassed yet" in result.output.lower()
    assert ask.ask_state(item).kind == ask.FOUND
    assert doorman.has_bypass(item) is False


@pytest.mark.parametrize(
    ("reason", "expected"),
    [
        ("the door is jammed", "the door is jammed. May I use the bypass?"),
        ("the door is jammed.", "the door is jammed. May I use the bypass?"),
        ("is the door wrong about this?", "is the door wrong about this? May I use the bypass?"),
        ("the door is jammed!  ", "the door is jammed! May I use the bypass?"),
    ],
)
def test_the_question_to_him_is_always_two_sentences_whatever_reason_i_typed(reason, expected):
    """Aether found the reason and the question running together when my reason had no full stop of its own.

    A question mark or exclamation mark is kept as typed, because turning his question into a statement changes it.
    """
    text = ask.question_for_him("wi-x", reason)
    assert expected in text
    assert ".." not in text, "a reason that already ended in a full stop must not get a second one"


def test_a_bypass_with_no_ask_and_no_emergency_is_refused(item):
    result = _work_item(
        "bypass", item, "--reason", "the door is wrong about this edit and I need past it"
    )
    assert result.exit_code != 0
    assert "ask-bypass" in result.output
    assert doorman.has_bypass(item) is False


def test_his_words_with_no_ask_recorded_carry_nothing(item, monkeypatch, tmp_path):
    _use_transcript(monkeypatch, _transcript(tmp_path, [(time.time(), _ANSWER)]))
    result = _work_item("bypass", item, "--reason", _WHY, "--his-words", _ANSWER)
    assert result.exit_code == 2
    assert "ask" in result.output.lower()
    assert doorman.has_bypass(item) is False


def test_his_order_from_before_the_ask_cannot_become_a_yes(item, monkeypatch, tmp_path):
    """The 3:50 PM case, through the real command."""
    path = _transcript(tmp_path, [(time.time() - 600, _EARLIER)])
    _use_transcript(monkeypatch, path)
    assert _work_item("ask-bypass", item, "--why", _WHY).exit_code == 0
    result = _work_item("bypass", item, "--reason", _WHY, "--his-words", _EARLIER)
    assert result.exit_code == 2
    assert doorman.has_bypass(item) is False


def test_his_message_after_the_ask_carries_the_bypass_and_the_record_holds_the_pair(
    item, monkeypatch, tmp_path
):
    assert _work_item("ask-bypass", item, "--why", _WHY).exit_code == 0
    path = _transcript(tmp_path, [(time.time() + 30, _ANSWER)])
    _use_transcript(monkeypatch, path)
    result = _work_item("bypass", item, "--reason", _WHY, "--his-words", _ANSWER)
    assert result.exit_code == 0, result.output
    assert doorman.has_bypass(item) is True
    (row,) = _rows(tmp_path)
    assert _WHY in row[1], "the question I put to him is stored in the record"
    assert row[2] == _ANSWER, "his words are stored beside it"
    assert "approved" not in result.output.lower(), "nothing here says he approved"


def test_one_ask_is_spent_by_one_bypass(item, monkeypatch, tmp_path):
    assert _work_item("ask-bypass", item, "--why", _WHY).exit_code == 0
    _use_transcript(monkeypatch, _transcript(tmp_path, [(time.time() + 30, _ANSWER)]))
    assert _work_item("bypass", item, "--reason", _WHY, "--his-words", _ANSWER).exit_code == 0
    again = _work_item("bypass", item, "--reason", _WHY, "--his-words", _ANSWER)
    assert again.exit_code == 2
    assert len(_rows(tmp_path)) == 1


def test_a_second_ask_while_one_is_waiting_is_refused(item):
    assert _work_item("ask-bypass", item, "--why", _WHY).exit_code == 0
    assert _work_item("ask-bypass", item, "--why", _WHY).exit_code != 0


def test_an_emergency_is_counted_and_marked_in_the_record(item, tmp_path):
    assert doorman.emergency_count() == 0
    result = _work_item(
        "bypass",
        item,
        "--reason",
        "the build door will not let me repair itself",
        "--emergency",
        _EMERGENCY,
    )
    assert result.exit_code == 0, result.output
    assert doorman.has_bypass(item) is True
    assert doorman.emergency_count() == 1
    (row,) = _rows(tmp_path)
    assert "EMERGENCY" in row[1] and _EMERGENCY in row[1]
    assert row[2] == "", "an emergency carries no words of his"


def test_an_emergency_needs_a_real_sentence_and_cannot_be_mixed_with_his_words(item):
    short = _work_item("bypass", item, "--reason", _WHY, "--emergency", "it is urgent")
    assert short.exit_code != 0
    mixed = _work_item(
        "bypass", item, "--reason", _WHY, "--emergency", _EMERGENCY, "--his-words", _ANSWER
    )
    assert mixed.exit_code != 0
    assert doorman.has_bypass(item) is False


def test_the_door_text_teaches_the_ask_first_command_and_shows_the_emergency_number(item):
    text = doorman._refusal_text(item, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert f"work-item ask-bypass {item}" in text
    assert "work-item bypass" in text
    assert "emergenc" in text.lower()


def test_the_ask_command_is_part_of_the_escape_so_a_shut_door_cannot_block_it():
    command = 'divineos work-item ask-bypass wi-x --why "the door is jammed shut"'
    assert doorman.is_the_escape({"command": command}) is True


def test_an_item_the_door_knows_but_never_made_a_folder_for_can_still_ask(monkeypatch, tmp_path):
    monkeypatch.setattr(doorman, "_get_db_path", lambda: tmp_path / "work_items.db")
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(ask, "divineos_home", lambda: tmp_path)
    import shutil

    item_id = doorman.open_item(trigger="tests")
    # Every item opened before the door began making folders has none; a new one does, so remove it to be that item.
    shutil.rmtree(tmp_path / "build_items" / item_id, ignore_errors=True)
    assert not marks.opened(item_id)
    result = _work_item("ask-bypass", item_id, "--why", _WHY)
    assert result.exit_code == 0, result.output
