"""His open corrections reach the work door in the same list as his open asks, and can be tied to.

Dad, 2026-12-14 9:49 PM, ordering the effort fix built: his asks and corrections were being filed and read past.
The numbers measured that night: 164 corrections filed, 11 ever became structure; the work door read his 7 open
asks and never his 113 open corrections. The same two-lists-one-word fault was found and fixed in `asks` that
afternoon; this is the same fault one level down.

Walk walk-0b6d4107247d, pinned here:
- Hinton / Beer / Hawking: one representation. The door lists asks and corrections together, and either can be
  tied to, so a filed correction stays a live row until a fix exists and is not stranded in a worklist.
- Dijkstra: the invariant is tying is mine and closing is not. A correction tie never closes anything; the station
  that reads a tie says plainly that only a fix with a file and a test closes a correction.
- Yudkowsky: the laziest road (a filler sentence) stays open on purpose and is named; the defence is that the
  sentence is stored and read by people. A test says the floor is the same one the ask tie has.
- Tannen: his words are shown as filed, shortened, never only my label.
- NEVER A LOCK ON A BROKEN STORE: a raising correction store lets work through, like the asks store.
"""

from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import andrew_correction_tracker as act
from divineos.core import andrew_request_repeats as rr
from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

_ITEM = "wi-corr-1"
_HOW = "This piece builds the structure that answers his correction about being heard."
_WORDS = "Dad 2026-12-14 9:45 PM, verbatim: 'What a neutral fucking response.. may as well be speaking to a wall'"
_ASK_WORDS = "please make the circle part of the structure so that it cannot be dropped"
_ASK_PLAIN = "He wants the circle built into the house so dropping it is not possible."


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(act, "divineos_home", lambda: tmp_path)
    marks.open_item(_ITEM)


def _bind_correction(item: str, correction: int, how: str | None = None):
    args = ["work-item", "bind", item, "--correction", str(correction)]
    if how is not None:
        args += ["--how", how]
    return CliRunner().invoke(cli, args)


def test_with_only_an_open_correction_an_untied_item_is_not_tied():
    act.file_correction(_WORDS)
    assert doorman.his_ask_tied(_ITEM) is False


def test_with_nothing_open_nothing_is_required():
    assert doorman.his_ask_tied(_ITEM) is True


def test_a_correction_tie_with_a_sentence_ties_the_item_and_is_stored_where_others_can_read_it():
    cid = act.file_correction(_WORDS)
    marks.bind_to_correction(_ITEM, cid, _HOW)
    stored = json.loads(
        (marks._item_dir(_ITEM) / "bound_correction.json").read_text(encoding="utf-8")
    )
    assert stored == {"correction_id": cid, "how": _HOW}
    assert marks.tie_state(_ITEM) == "bound"
    assert doorman.his_ask_tied(_ITEM) is True


def test_a_correction_tie_needs_the_same_sentence_floor_as_an_ask_tie():
    cid = act.file_correction(_WORDS)
    with pytest.raises(marks.MarkRefused):
        marks.bind_to_correction(_ITEM, cid, "too short")
    assert marks.tie_state(_ITEM) is None


def test_a_correction_tie_does_not_pretend_to_be_an_ask_tie():
    cid = act.file_correction(_WORDS)
    marks.bind_to_correction(_ITEM, cid, _HOW)
    assert marks.bound_request_of(_ITEM) is None
    assert marks.bound_correction_of(_ITEM) == cid


def test_the_station_that_reads_a_tie_says_a_correction_is_closed_by_a_fix_and_never_by_the_tie():
    cid = act.file_correction(_WORDS)
    marks.bind_to_correction(_ITEM, cid, _HOW)
    result = marks.check(_ITEM, "his_word")
    assert result.state == marks.MISSING, "a tie never closes a correction"
    assert f"#{cid}" in result.why
    assert "fix" in result.why.lower()


def test_the_command_ties_to_a_correction_and_prints_the_sentence_back():
    cid = act.file_correction(_WORDS)
    result = _bind_correction(_ITEM, cid, _HOW)
    assert result.exit_code == 0, result.output
    assert _HOW in result.output
    assert marks.bound_correction_of(_ITEM) == cid


def test_the_command_refuses_a_correction_that_does_not_exist_and_writes_nothing():
    result = _bind_correction(_ITEM, 9999, _HOW)
    assert result.exit_code != 0
    assert "9999" in result.output
    assert marks.tie_state(_ITEM) is None


def test_the_command_refuses_both_an_ask_and_a_correction_in_one_tie():
    cid = act.file_correction(_WORDS)
    rid = rr.open_request(_ASK_WORDS, _ASK_PLAIN)
    result = CliRunner().invoke(
        cli,
        [
            "work-item",
            "bind",
            _ITEM,
            "--request",
            str(rid),
            "--correction",
            str(cid),
            "--how",
            _HOW,
        ],
    )
    assert result.exit_code != 0
    assert marks.tie_state(_ITEM) is None


def test_the_command_refuses_neither_an_ask_nor_a_correction():
    result = CliRunner().invoke(cli, ["work-item", "bind", _ITEM, "--how", _HOW])
    assert result.exit_code != 0
    assert marks.tie_state(_ITEM) is None


def test_a_tie_to_a_correction_is_never_silently_re_pointed_to_an_ask():
    cid = act.file_correction(_WORDS)
    rid = rr.open_request(_ASK_WORDS, _ASK_PLAIN)
    assert _bind_correction(_ITEM, cid, _HOW).exit_code == 0
    again = CliRunner().invoke(
        cli, ["work-item", "bind", _ITEM, "--request", str(rid), "--how", _HOW]
    )
    assert again.exit_code != 0
    assert marks.bound_correction_of(_ITEM) == cid
    assert marks.bound_request_of(_ITEM) is None


def test_the_doorman_lists_his_open_corrections_in_his_words_with_the_command_to_tie():
    cid = act.file_correction(_WORDS)
    text = "\n".join(doorman._his_asks_section(_ITEM))
    assert "neutral" in text, "his own words as filed, not only a label"
    assert f"divineos work-item bind {_ITEM} --correction {cid} --how" in text


def test_a_long_correction_cannot_push_the_rest_off_the_screen():
    act.file_correction("Dad said: " + "x" * 5000)
    text = "\n".join(doorman._his_asks_section(_ITEM))
    assert len(text) < 4000


def test_asks_and_corrections_appear_together_when_both_are_open():
    rid = rr.open_request(_ASK_WORDS, _ASK_PLAIN)
    cid = act.file_correction(_WORDS)
    text = "\n".join(doorman._his_asks_section(_ITEM))
    assert f"--request {rid}" in text
    assert f"--correction {cid}" in text


def test_a_correction_store_that_raises_never_holds_the_work(monkeypatch):
    def boom():
        raise RuntimeError("store gone")

    monkeypatch.setattr(act, "list_open", boom)
    assert doorman.his_ask_tied(_ITEM) is True


def test_a_correction_store_that_raises_is_said_aloud_in_the_section(monkeypatch):
    def boom():
        raise RuntimeError("store gone")

    rr.open_request(_ASK_WORDS, _ASK_PLAIN)
    monkeypatch.setattr(act, "list_open", boom)
    text = "\n".join(doorman._his_asks_section(_ITEM))
    assert "corrections" in text.lower() and "could not be read" in text


# ---- composed with Aria's belt (--message): three sources, one exactly-one-of ----


def test_a_message_and_a_correction_in_one_tie_are_refused_and_write_nothing():
    cid = act.file_correction(_WORDS)
    result = CliRunner().invoke(
        cli,
        [
            "work-item",
            "bind",
            _ITEM,
            "--message",
            "abcd1234",
            "--correction",
            str(cid),
            "--how",
            _HOW,
        ],
    )
    assert result.exit_code != 0
    assert marks.tie_state(_ITEM) is None


def test_the_same_sentence_on_a_correction_tie_and_an_ask_tie_is_refused():
    """Aria's rule (walk-790bf877a045) reaches corrections too: a sentence two ties share is about neither."""
    cid = act.file_correction(_WORDS)
    rid = rr.open_request(_ASK_WORDS, _ASK_PLAIN)
    marks.open_item("wi-corr-2")
    marks.bind_to_request("wi-corr-2", rid, _HOW)
    with pytest.raises(marks.MarkRefused):
        marks.bind_to_correction(_ITEM, cid, _HOW)
    assert marks.tie_state(_ITEM) is None


def test_the_same_sentence_on_two_correction_ties_is_refused():
    first = act.file_correction(_WORDS)
    second = act.file_correction("Dad said: a different correction with its own words")
    marks.open_item("wi-corr-2")
    marks.bind_to_correction("wi-corr-2", first, _HOW)
    with pytest.raises(marks.MarkRefused):
        marks.bind_to_correction(_ITEM, second, _HOW)
