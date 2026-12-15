"""His newest words are in front of me at the door, and tying work to one of them opens its row.

2026-12-14, 9:30 PM. Dad: the build flow was not enforced for his asks. Measured that night: of 24,531 messages
kept, 317 were ever sorted and 2 became a row, because a row opens only when a message is sorted as a build, and the
sort is my hand. The sort lock that forced it was removed by him on 2026-10-03 (a wait of minutes on every message),
and a nearest-neighbour classifier over the 269 labels he has is near chance (accuracy 0.50 against 0.46 for guessing).
So nothing here classifies him. The door prints his newest words, each with a short id, and `work-item bind --message
<id> --how "<one sentence>"` opens the row from his verbatim message and ties the work to it.

Walk walk-790bf877a045, pinned here:
- Bengio: the bind line is a copy of what the door prints, so tying to his words is the easiest path.
- Breaker: the same how-sentence on two ties is refused; nothing here ever closes a row; the weak spot (a tie is my
  judgement, an angry long message can be tied to) is stored where he and Aletheia can read it.
- Knuth: no new words, an unreadable store, a short message, a short or ambiguous id, a withdrawn copy, a message that
  already has a row.
- Wayne: the invariant is that a row opened from a message holds his message verbatim; open-and-link first, tie second,
  so a retry reuses the row and never opens a second.
"""

from __future__ import annotations

import json
import sqlite3
import time

import click
import pytest
from click.testing import CliRunner

from divineos.cli.work_item_commands import register
from divineos.core import andrew_request_repeats as rr
from divineos.core import his_asks
from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

_ITEM = "wi-msg-1"
_ORDER = "please make the order of his become a row the moment he says it"
_HOW = "This work makes his newest words reachable at the door, which is what he asked for."


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    monkeypatch.setenv(his_asks._OVERRIDE, str(tmp_path / "asks.db"))
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    marks.open_item(_ITEM)


def _keep(
    text: str,
    uuid: str,
    said_at: str = "2026-12-14T21:00:00.000+00:00",
    state: str = his_asks.FILED,
    seat: str = "aria",
) -> None:
    conn = his_asks._conn()
    try:
        conn.execute(
            "INSERT INTO messages (candidate_id, prompt_id, uuid, his_text, said_at, seat, state, filed_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (f"cand-{uuid}", "p", uuid, text, said_at, seat, state, time.time()),
        )
        conn.commit()
    finally:
        conn.close()


def _cli() -> click.Group:
    root = click.Group("root")
    register(root)
    return root


def _bind(*args: str):
    return CliRunner().invoke(_cli(), ["work-item", "bind", _ITEM, *args])


def test_the_newest_words_are_listed_newest_first_with_a_short_id():
    _keep(
        "an older thing he said that is long enough to be an ask",
        "aaaaaaaa-0001",
        "2026-12-14T20:00:00.000+00:00",
    )
    _keep(_ORDER, "bbbbbbbb-0002", "2026-12-14T21:00:00.000+00:00")
    got = his_asks.newest_without_a_row(limit=4)
    assert [g.message_id for g in got] == ["bbbbbbbb-0002", "aaaaaaaa-0001"]
    assert got[0].his_text == _ORDER


def test_a_withdrawn_copy_and_a_message_too_short_to_open_a_row_are_not_listed():
    _keep(_ORDER, "cccccccc-0003", state=his_asks.WITHDRAWN)
    _keep("Proceed", "dddddddd-0004")
    assert his_asks.newest_without_a_row() == []


_MACHINE_NOTICE = (
    "<task-notification> <summary>Stop hook feedback</summary> </task-notification> "
    "<system-reminder> Stop hook blocking error from command PostToolUse:Write: FAILED tests </system-reminder>"
)


def test_a_machine_notice_kept_at_the_door_is_never_offered_as_his_words():
    """Found by the first live run, 2026-12-14: the test hook's own output was the newest 'message of his'."""
    _keep(_MACHINE_NOTICE, "0a0a0a0a-0007", "2026-12-14T22:00:00.000+00:00")
    _keep(_ORDER, "0b0b0b0b-0008", "2026-12-14T21:00:00.000+00:00")
    assert [g.message_id for g in his_asks.newest_without_a_row()] == ["0b0b0b0b-0008"]


def test_a_machine_notice_cannot_be_turned_into_a_row_of_his():
    _keep(_MACHINE_NOTICE, "0c0c0c0c-0009")
    with pytest.raises(his_asks.HisAsksRefused, match="not his"):
        his_asks.open_row_from_message("0c0c0c0c", seat="aria")
    with rr._conn() as conn:
        assert conn.execute("SELECT COUNT(*) FROM requests").fetchone()[0] == 0


def test_a_message_that_already_has_a_row_is_not_listed_again():
    _keep(_ORDER, "eeeeeeee-0005")
    his_asks.open_row_from_message("eeeeeeee", seat="aria")
    assert his_asks.newest_without_a_row() == []


def test_a_message_a_person_sorted_as_not_an_ask_is_not_offered():
    _keep(_ORDER, "ffffffff-0006")
    conn = his_asks._conn()
    try:
        conn.execute(
            "INSERT INTO sorts (uuid, kind, reason, seat, addressed_to, sorted_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                "ffffffff-0006",
                "not_an_ask",
                "chatter, said as a feeling and not a request",
                "aria",
                "aria",
                time.time(),
            ),
        )
        conn.commit()
    finally:
        conn.close()
    assert his_asks.newest_without_a_row() == []


def test_an_unreadable_store_is_none_and_never_an_empty_list(monkeypatch):
    def _locked():
        raise sqlite3.OperationalError("locked")

    monkeypatch.setattr(his_asks, "_conn", _locked)
    assert his_asks.newest_without_a_row() is None


def test_opening_a_row_from_a_message_keeps_his_words_verbatim_and_links_it():
    _keep(_ORDER, "11111111-aaaa")
    request_id, words = his_asks.open_row_from_message("11111111", seat="aria")
    assert words == _ORDER
    with rr._conn() as conn:
        row = conn.execute(
            "SELECT verbatim, status FROM requests WHERE id = ?", (request_id,)
        ).fetchone()
    assert row == (_ORDER, rr.OPEN)
    conn = his_asks._conn()
    try:
        linked = conn.execute(
            "SELECT request_id FROM links WHERE uuid = ?", ("11111111-aaaa",)
        ).fetchone()
    finally:
        conn.close()
    assert linked == (request_id,)


def test_asking_twice_reuses_the_row_and_never_opens_a_second():
    _keep(_ORDER, "22222222-bbbb")
    first, _ = his_asks.open_row_from_message("22222222", seat="aria")
    second, _ = his_asks.open_row_from_message("22222222", seat="aria")
    assert first == second
    with rr._conn() as conn:
        assert conn.execute("SELECT COUNT(*) FROM requests").fetchone()[0] == 1


@pytest.mark.parametrize(
    "prefix",
    ["", "1234567", "zzzzzzzz", "%%%%%%%%", "99999999"],
    ids=["empty", "seven-chars", "not-hex", "wildcards", "unknown"],
)
def test_a_bad_or_unknown_id_is_refused(prefix):
    _keep(_ORDER, "33333333-cccc")
    with pytest.raises(his_asks.HisAsksRefused):
        his_asks.open_row_from_message(prefix, seat="aria")


def test_a_prefix_that_matches_two_messages_is_refused():
    _keep(_ORDER, "44444444-aaaa")
    _keep("another long thing that he said and that could also be an ask", "44444444-bbbb")
    with pytest.raises(his_asks.HisAsksRefused, match="more than one"):
        his_asks.open_row_from_message("44444444", seat="aria")


def test_a_withdrawn_copy_is_refused():
    _keep(_ORDER, "55555555-dddd", state=his_asks.WITHDRAWN)
    with pytest.raises(his_asks.HisAsksRefused, match="copy"):
        his_asks.open_row_from_message("55555555", seat="aria")


def test_a_message_too_short_to_be_read_back_is_refused():
    _keep("Ok go ahead", "77777777-ffff")
    with pytest.raises(his_asks.HisAsksRefused, match="20"):
        his_asks.open_row_from_message("77777777", seat="aria")


def test_the_bind_command_ties_the_work_to_a_row_opened_from_his_message():
    _keep(_ORDER, "88888888-aaaa")
    result = _bind("--message", "88888888", "--how", _HOW)
    assert result.exit_code == 0, result.output
    assert marks.bound_request_of(_ITEM) is not None
    assert doorman.his_ask_tied(_ITEM) is True
    stored = json.loads((marks._item_dir(_ITEM) / "bound_request.json").read_text(encoding="utf-8"))
    assert stored["how"] == _HOW, "the sentence is stored beside the tie where others can read it"
    assert "Only his own words close it" in result.output


def test_how_is_required_and_must_be_a_sentence_when_binding_to_a_message():
    _keep(_ORDER, "99999999-aaaa")
    assert _bind("--message", "99999999").exit_code != 0
    assert _bind("--message", "99999999", "--how", "ok").exit_code != 0
    assert marks.bound_request_of(_ITEM) is None


def test_exactly_one_of_a_request_number_or_a_message_is_required():
    _keep(_ORDER, "aaaaaaaa-1111")
    rid = rr.open_request(_ORDER, "He wants his order to become a row the moment he says it.")
    assert _bind().exit_code != 0
    both = _bind("--request", str(rid), "--message", "aaaaaaaa", "--how", _HOW)
    assert both.exit_code != 0
    assert marks.bound_request_of(_ITEM) is None


def test_the_same_how_sentence_on_a_second_tie_is_refused():
    _keep(_ORDER, "bbbbbbbb-1111")
    _keep("a second order of his, long enough to be read back later on", "cccccccc-1111")
    assert _bind("--message", "bbbbbbbb", "--how", _HOW).exit_code == 0
    marks.open_item("wi-msg-2")
    again = CliRunner().invoke(
        _cli(),
        [
            "work-item",
            "bind",
            "wi-msg-2",
            "--message",
            "cccccccc",
            "--how",
            "  " + _HOW.upper() + " ",
        ],
    )
    assert again.exit_code != 0
    assert "same sentence" in again.output
    assert marks.bound_request_of("wi-msg-2") is None


def test_the_door_prints_his_newest_words_and_the_bind_line_for_them():
    _keep(_ORDER, "dddddddd-1111")
    text = doorman._refusal_text(_ITEM, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "dddddddd" in text
    assert "make the order of his become a row" in text
    assert f"work-item bind {_ITEM} --message dddddddd" in text


def test_the_door_says_so_when_his_words_could_not_be_read(monkeypatch):
    monkeypatch.setattr(his_asks, "newest_without_a_row", lambda limit=4: None)
    text = doorman._refusal_text(_ITEM, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "could not be read" in text
