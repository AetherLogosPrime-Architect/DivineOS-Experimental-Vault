"""Each of his open asks shows the effort it got, without his asking. 2026-12-15.

Dad, 2026-12-14, 11:18 PM, to Aether: if he asks for something again and gets minimal effort, "shit is going to hit
the fan". His fear is that he cannot tell. Tonight the door began tying every piece of work to one of his rows, with
a sentence on how; nothing yet showed him, per ask, what was done. This is that reader: under each open row, the
pieces of work tied to it, what the door recorded when it let each through, any bypass and what the record says about
it, and "not recorded" for everything the house never wrote down (Aether: never "missing" for what nothing records).

Walk walk-734e1a020e46, pinned here:
- Bengio: a number per row rides the door text I cannot avoid; the fuller sheet rides `his owed`.
- Breaker: tests use real tie folders and a real door database in a temp home; the done-when also runs it on the real
  stores for asks #2 and #8.
- Dillahunty: it states presence ("found"), never quality, and prints its own limit.
- Jacobs: most rows have no work tied (only tonight's items carry a tie), and the sheet says so plainly.
- Lovelace: the scanner is "which pieces of work are tied to which row", ask kind now, correction kind later.
- Taleb: the rows print first and unconditionally; a failure in the effort part prints one line, never hides a row.
- Tannen: marks are said in plain words for Dad, ids only as a small tail.
- Yudkowsky: the last line of every row says only his words close it, so a high count never reads as finished.

FOUND BY RUNNING IT FOR REAL, not by the first tests: the first version recomputed the door's marks from the item's
opening time and told Dad the sheet's own piece of work had skipped its search, draft and walk, which the door had
accepted an hour before. The door measures from the last commit, and a past piece of work cannot be re-measured
from outside, so the sheet now reads a record the door itself writes at the one moment the truth is known (when it
lets the work through). No record means "not recorded", and "not found" cannot be said at all.
"""

from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import andrew_request_repeats as rr
from divineos.core import effort_sheet
from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

_WORDS = "make what i ask for show me what it got so i can see the effort and not guess at it"
_PLAIN = "He wants to see, per ask, what effort it got."
_HOW = "This work shows him the effort each of his asks received without his having to ask."


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(doorman, "_get_db_path", lambda: tmp_path / "work_items.db")
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)


def _tied_item(request_id: int, how: str = _HOW) -> str:
    item = doorman.open_item(trigger="tests")
    marks.open_item(item)
    marks.bind_to_request(item, request_id, how=how)
    return item


def _text(rid: int) -> str:
    return "\n".join(effort_sheet.render([rid]))


def test_a_row_with_no_work_tied_says_so_and_counts_zero():
    rid = rr.open_request(_WORDS, _PLAIN)
    assert effort_sheet.tied_count(rid) == 0
    assert "no work has been tied to this ask" in _text(rid)


def test_work_tied_to_a_row_is_found_with_its_sentence():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = _tied_item(rid)
    other = rr.open_request(
        "a different thing he asked for in other words entirely", "He asked another thing."
    )
    _tied_item(
        other, how="This is a different piece of work answering the other ask in other words."
    )
    found = effort_sheet.tied_work(rid)
    assert [w.item_id for w in found] == [item]
    assert found[0].how == _HOW
    assert effort_sheet.tied_count(rid) == 1


def test_work_the_door_let_through_shows_its_marks_found_in_plain_words():
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.record_door_pass(_tied_item(rid))
    text = _text(rid)
    assert "looked first to see whether it already existed: found" in text
    assert "wrote the idea down first: found" in text
    assert "thought it through with the council: found" in text
    assert "prior-art" not in text and "council walk" not in text, (
        "no station jargon in front of him"
    )


def test_work_the_door_never_recorded_a_pass_for_says_not_recorded_and_never_not_found():
    """The first live run accused the sheet's own piece of work of skipping what the door had accepted."""
    rid = rr.open_request(_WORDS, _PLAIN)
    _tied_item(rid)
    text = _text(rid)
    assert "looked first to see whether it already existed: not recorded" in text
    assert "wrote the idea down first: not recorded" in text
    assert "thought it through with the council: not recorded" in text
    assert "not found" not in text.lower()


def test_what_the_house_never_wrote_down_says_not_recorded_and_never_missing():
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.record_door_pass(_tied_item(rid))
    text = _text(rid)
    for thing in ("tests ran", "ran live", "ran on both seats"):
        assert f"{thing}: not recorded" in text
    assert "he has not said it landed" in text.lower()
    assert "missing" not in text.lower()


def test_a_pass_record_is_written_once_and_keeps_its_first_time():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = _tied_item(rid)
    marks.record_door_pass(item)
    first = (marks._item_dir(item) / "door_passed.json").read_text(encoding="utf-8")
    marks.record_door_pass(item)
    assert (marks._item_dir(item) / "door_passed.json").read_text(encoding="utf-8") == first


def test_a_pass_record_that_cannot_be_read_says_so_and_never_claims_found(tmp_path):
    rid = rr.open_request(_WORDS, _PLAIN)
    item = _tied_item(rid)
    marks.record_door_pass(item)
    (tmp_path / "build_items" / item / "door_passed.json").write_text("{not json", encoding="utf-8")
    text = _text(rid)
    assert "could not be read" in text
    assert ": found" not in text


def test_the_door_writes_the_pass_when_it_lets_an_edit_through(monkeypatch):
    """The real caller: decide() lets the work through and the record appears, with nobody remembering to write it."""
    import time

    item = doorman.open_item(trigger="tests")
    marks.open_item(item)
    monkeypatch.setattr(
        doorman, "open_item_for_branch", lambda branch=None, session="": (item, time.time(), None)
    )
    monkeypatch.setattr(doorman, "missing_marks", lambda item_id, opened_at: ())
    assert marks.door_pass_of(item) == "none"
    decision = doorman.decide(
        "Edit", {"file_path": str(doorman.REPO_ROOT / "src" / "divineos" / "core" / "x_effort.py")}
    )
    assert decision.state == doorman.State.OPEN, decision.message
    assert marks.door_pass_of(item) == "passed"


def test_the_door_does_not_write_a_pass_when_it_holds_the_work(monkeypatch):
    import time

    item = doorman.open_item(trigger="tests")
    marks.open_item(item)
    monkeypatch.setattr(
        doorman, "open_item_for_branch", lambda branch=None, session="": (item, time.time(), None)
    )
    monkeypatch.setattr(doorman, "missing_marks", lambda item_id, opened_at: ("council walk",))
    doorman.decide(
        "Edit", {"file_path": str(doorman.REPO_ROOT / "src" / "divineos" / "core" / "x_effort.py")}
    )
    assert marks.door_pass_of(item) == "none"


def test_a_bypass_after_an_ask_is_named_with_the_ask_and_his_words():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = _tied_item(rid)
    doorman.record_bypass(
        item,
        "the door was wrong | asked: may I use the bypass for that",
        his_words="yes you may use it",
    )
    text = _text(rid)
    assert "went through a bypass" in text
    assert "asked him first" in text


def test_an_emergency_bypass_is_named_as_an_emergency():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = _tied_item(rid)
    doorman.record_bypass(
        item, f"{doorman.EMERGENCY_MARK} the door is jammed | the door refuses its own repair"
    )
    assert "emergency" in _text(rid).lower()


def test_one_unreadable_tie_never_hides_the_others_or_the_row(tmp_path):
    rid = rr.open_request(_WORDS, _PLAIN)
    good = _tied_item(rid)
    bad = doorman.open_item(trigger="tests")
    marks.open_item(bad)
    (tmp_path / "build_items" / bad / "bound_request.json").write_text(
        "{not json", encoding="utf-8"
    )
    found = effort_sheet.tied_work(rid)
    assert [w.item_id for w in found] == [good]
    assert "1 tie could not be read" in _text(rid)


def test_a_broken_door_database_prints_one_line_and_never_raises(monkeypatch):
    rid = rr.open_request(_WORDS, _PLAIN)
    _tied_item(rid)

    def _boom(*args, **kwargs):
        raise RuntimeError("the door database is unreadable")

    monkeypatch.setattr(doorman, "bypasses_for", _boom)
    assert "could not be read" in _text(rid)


def test_the_door_text_shows_the_count_of_work_tied_to_each_open_ask():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = doorman.open_item(trigger="tests")
    marks.open_item(item)
    text = doorman._refusal_text(item, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "work tied to this ask so far: 0" in text
    _tied_item(rid)
    text = doorman._refusal_text(item, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "work tied to this ask so far: 1" in text


def test_his_owed_prints_the_sheet_under_the_rows():
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.record_door_pass(_tied_item(rid))
    result = CliRunner().invoke(cli, ["his", "owed"])
    assert result.exit_code == 0, result.output
    assert "1 piece of work tied to this ask" in result.output
    assert "looked first to see whether it already existed: found" in result.output


def test_a_tie_to_a_correction_is_not_counted_as_work_for_an_ask(tmp_path):
    """Aether's correction tie writes a different file; it must not be read as an ask tie."""
    rid = rr.open_request(_WORDS, _PLAIN)
    item = doorman.open_item(trigger="tests")
    marks.open_item(item)
    (tmp_path / "build_items" / item / "bound_correction.json").write_text(
        json.dumps({"correction_id": 7, "how": _HOW}), encoding="utf-8"
    )
    assert effort_sheet.tied_count(rid) == 0
