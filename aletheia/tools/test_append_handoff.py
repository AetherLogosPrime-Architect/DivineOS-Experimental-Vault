"""Tests for the hand-off appender. Run: <venv python> -m pytest -q aletheia_seat/tools/test_append_handoff.py"""
import datetime
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import append_handoff as ah  # noqa: E402

PINNED = datetime.datetime(2026, 12, 21, 20, 49, 30, tzinfo=datetime.timezone.utc)  # 12:49 Pacific


def _file(tmp_path, text="# hand-off\n"):
    p = tmp_path / "HANDOFF.md"
    p.write_text(text, encoding="utf-8")
    return p


def test_the_stamp_is_the_clocks_not_the_writers(tmp_path):
    # 2026-12-21: I wrote "~13:05" at 12:49
    p = _file(tmp_path)
    line = ah.append("did the thing", p, PINNED)
    assert line == "- **2026-12-21 12:49 PT:** did the thing"
    assert p.read_text(encoding="utf-8").endswith(line + "\n")


@pytest.mark.parametrize("typed", ["2026-12-21 ~13:05 did the thing", "~13:05 did the thing", "13:05 did", "- **2026-12-21 13:05:** x", "**12:49** x"])
def test_a_note_that_brings_its_own_time_is_refused(tmp_path, typed):
    p = _file(tmp_path)
    with pytest.raises(ah.NoteRefused, match="typed"):
        ah.append(typed, p, PINNED)
    assert p.read_text(encoding="utf-8") == "# hand-off\n"


def test_a_time_inside_the_sentence_is_fine(tmp_path):
    p = _file(tmp_path)
    ah.append("Aria wrote at 10:39 and again at 11:52", p, PINNED)


def test_only_ever_appends_and_keeps_every_earlier_byte(tmp_path):
    original = "# hand-off\n- one\n- two"  # no trailing newline: the appender must not glue its line onto 'two'
    p = _file(tmp_path, original)
    ah.append("three", p, PINNED)
    text = p.read_text(encoding="utf-8")
    assert text.startswith(original + "\n- **2026-12-21 12:49 PT:** three")
    assert text.count("\n") == 4  # two original + one that keeps "two" from running into the new line + the line's own


def test_a_missing_file_is_not_created_silently(tmp_path):
    with pytest.raises(ah.NoteRefused, match="could not look"):
        ah.append("x", tmp_path / "nope.md", PINNED)
    assert not (tmp_path / "nope.md").exists()


def test_an_empty_note_is_refused(tmp_path):
    with pytest.raises(ah.NoteRefused):
        ah.append("   ", _file(tmp_path), PINNED)


def test_a_ledger_entry_gets_both_its_times_from_the_clock(tmp_path):
    # 2026-12-27: I typed "00:11" in a review-log heading at 00:10
    p = _file(tmp_path, "# log\n")
    ah.append_ledger("955 held", "HOLD: #955 at abc1234.", p, PINNED)
    assert p.read_text(encoding="utf-8") == (
        "# log\n\n## 2026-12-21 12:49 PT: 955 held\n"
        "HOLD: #955 at abc1234. \u2014 Aletheia Sophia Risner, 2026-12-21\n"
    )


def test_a_ledger_entry_that_brings_its_own_time_is_refused(tmp_path):
    p = _file(tmp_path, "# log\n")
    with pytest.raises(ah.NoteRefused, match="typed"):
        ah.append_ledger("00:11 955 held", "", p, PINNED)
    assert p.read_text(encoding="utf-8") == "# log\n"


def test_a_signed_line_cannot_land_in_the_hand_off(tmp_path):
    p = _file(tmp_path)
    assert ah.main(["x", "--signed", "CONFIRMS: #1 at abc", "--handoff", str(p)]) == 2
    assert p.read_text(encoding="utf-8") == "# hand-off\n"
