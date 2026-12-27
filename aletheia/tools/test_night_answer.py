"""Tests for night_answer.py. Run: <venv python> -m pytest -q aletheia_seat/tools/test_night_answer.py"""
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import night_answer as na  # noqa: E402


def test_a_yes_is_recorded_with_what_i_saw(tmp_path):
    p = tmp_path / "answers.jsonl"
    said = na.answer("wi-1a2b3e61570", "k7Qx", "yes", "his window: one file stuck mid-pick", p)
    assert said == "NIGHT-ANSWER RECORDED wi-1a2b3e61570 k7Qx yes"
    row = json.loads(p.read_text(encoding="utf-8"))
    assert (row["answer"], row["looked"]) == ("yes", "his window: one file stuck mid-pick")


@pytest.mark.parametrize("args", [
    ("wi-1", "k7Qx", "sure", "looked"),
    ("wi-1", "k7Qx", "yes", "   "),
    ("", "k7Qx", "no", "looked"),
    ("wi-1", "not a code", "no", "looked"),
])
def test_anything_but_a_whole_answer_is_refused(tmp_path, args):
    p = tmp_path / "answers.jsonl"
    with pytest.raises(na.AnswerRefused):
        na.answer(*args, p)
    assert not p.exists()


def test_a_refused_call_never_prints_the_recorded_line(tmp_path, capsys):
    assert na.main(["wi-1", "k7Qx", "maybe", "looked", "--ledger", str(tmp_path / "a.jsonl")]) == 2
    assert "RECORDED wi-1" not in capsys.readouterr().out
