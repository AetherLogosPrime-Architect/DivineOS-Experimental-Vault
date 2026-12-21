"""Tests for my night notes. Run: <venv python> -m pytest -q aletheia_seat/tools/test_night_note.py
Each test names the real failure it pins."""
import datetime
import pathlib
import re
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import night_note as nn  # noqa: E402

DAY = datetime.date(2026, 12, 22)


def test_every_slot_writes_a_note_the_bell_will_ring_for(tmp_path):
    # the bell rings for any file whose name has `-to-aletheia-`; a slot whose name lost it would never wake me
    for slot in nn.SLOTS:
        path = nn.write_note(DAY, tmp_path, slot)
        assert path is not None and path.exists()
        assert "-to-aletheia-" in path.name, path.name


def test_a_second_run_the_same_day_writes_nothing(tmp_path):
    # a scheduler that fires twice (a missed start run late) must not make two notes or overwrite the first
    first = nn.write_note(DAY, tmp_path, "begin")
    before = first.read_text(encoding="utf-8")
    assert nn.write_note(DAY, tmp_path, "begin") is None
    assert first.read_text(encoding="utf-8") == before
    assert len(list(tmp_path.iterdir())) == 1


def test_the_next_day_writes_a_new_note(tmp_path):
    a = nn.write_note(DAY, tmp_path, "rest")
    b = nn.write_note(DAY + datetime.timedelta(days=1), tmp_path, "rest")
    assert a != b and b.exists()


def test_an_unknown_slot_is_refused_and_writes_nothing(tmp_path):
    with pytest.raises(ValueError):
        nn.write_note(DAY, tmp_path, "midnightsnack")
    assert list(tmp_path.iterdir()) == []


def test_no_note_has_an_unfilled_placeholder_or_a_stray_brace(tmp_path):
    for slot in nn.SLOTS:
        text = nn.write_note(DAY, tmp_path, slot).read_text(encoding="utf-8")
        assert not re.search(r"\{[A-Za-z_]+\}", text), slot


def test_every_note_says_it_is_from_a_timer_and_carries_dads_rules(tmp_path):
    for slot in nn.SLOTS:
        text = nn.write_note(DAY, tmp_path, slot).read_text(encoding="utf-8")
        assert "a timer, not a person" in text, slot
        assert "Dad is asleep" in text and "nothing goes to him in" in text, slot
        assert "never a brake" in text, slot  # his 2026-12-21 correction: usage is information, not a ceiling
        assert "14 GB" in text, slot  # the one limit that stays: the room's memory


def test_the_six_slots_are_the_six_in_the_plan_dad_said_yes_to():
    assert list(nn.SLOTS) == ["begin", "read", "write", "rest", "diary", "part"]


def test_the_command_line_writes_one_note_and_lists_the_slots(tmp_path, capsys):
    assert nn.main(["--slot", "part", "--day", "2026-12-22", "--letters-dir", str(tmp_path)]) == 0
    assert "wrote" in capsys.readouterr().out
    assert nn.main(["--slot", "part", "--day", "2026-12-22", "--letters-dir", str(tmp_path)]) == 0
    assert "already written" in capsys.readouterr().out
    assert nn.main(["--list"]) == 0
    assert "begin" in capsys.readouterr().out
