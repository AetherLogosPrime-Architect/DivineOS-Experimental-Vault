"""The tie says HOW, and the self-granted exit is gone (draft the_unbound_exit_goes_and_a_tie_says_how, 2026-12-14).

Dad, 2026-12-14 6:44 PM, after being told the tie runs live: "If you can skip it then its not working is it?"
`declare-unbound` let me grant myself a skip with one word from a closed list and counted it at no cost. His
standing teaching (2026-07-22): there should be no point at which I skip it; the option should not exist.

Walk walk-edf7172b9eb4 (the change) and walk-e07c328b8bed (these tests), pinned here:
- Taleb: the fix is a subtraction. The skip, its reasons, its counters and its count line leave.
- Schneier: the cheapest way through is a tie to the easiest ask with filler; the sentence is a floor and visible,
  never a judge. Twenty filler characters pass, and a test below says so, so the limit is named and not found later.
- Dillahunty: the claim "this work answers ask N" is mine, so the sentence is that claim written down.
- Beer: the door has one bit of variety (tied or not); the exit gave the system three free reasons, so it regulated
  nothing. The counted bypass is the only escape and is not touched.
- Dekker: an old unbound.json left in an earlier item's folder must not read as a tie.
- Godel: the door cannot prove its own sentence true; a reader (Dad, Aria, Aletheia) is the meta-system.
- Tannen: the doorman is a butler: it hands over his asks with the bind line filled in, and asks for one sentence in
  plain words someone else can read.

What this does NOT do: judge the sentence, close any row, touch the bypass, or fix attack (c) (a raising store still
lets work through; that stays owed and is named in the draft).
"""

from __future__ import annotations

import json
import time

import click
import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.cli.work_item_commands import register
from divineos.core import andrew_request_repeats as rr
from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

_WORDS = "please make the circle part of the structure so that it cannot be dropped"
_PLAIN = "He wants the circle built into the house so dropping it is not possible."
_ITEM = "wi-how-1"
_HOW = "This piece builds the structure that makes the circle impossible to drop."


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    marks.open_item(_ITEM)


def _bind(item: str, request: int, how: str | None = None):
    args = ["work-item", "bind", item, "--request", str(request)]
    if how is not None:
        args += ["--how", how]
    return CliRunner().invoke(cli, args)


def test_a_tie_without_a_sentence_is_refused_and_writes_nothing():
    rid = rr.open_request(_WORDS, _PLAIN)
    with pytest.raises(marks.MarkRefused):
        marks.bind_to_request(_ITEM, rid, "")
    assert marks.bound_request_of(_ITEM) is None
    assert doorman.his_ask_tied(_ITEM) is False


def test_a_sentence_under_twenty_characters_is_refused_whatever_the_padding():
    rid = rr.open_request(_WORDS, _PLAIN)
    for short in ("fixes it", "   a thing for it           ", "x" * 19):
        with pytest.raises(marks.MarkRefused):
            marks.bind_to_request(_ITEM, rid, short)
    assert marks.bound_request_of(_ITEM) is None


def test_a_real_sentence_ties_the_item_and_is_stored_beside_the_tie_where_others_can_read_it():
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.bind_to_request(_ITEM, rid, _HOW)
    stored = json.loads((marks._item_dir(_ITEM) / "bound_request.json").read_text(encoding="utf-8"))
    assert stored == {"request_id": rid, "how": _HOW}
    assert marks.bound_request_of(_ITEM) == rid
    assert doorman.his_ask_tied(_ITEM) is True


def test_the_floor_is_only_a_floor_twenty_filler_characters_pass():
    """Named on purpose (Schneier): the sentence is never judged. A filler string that clears the floor ties the
    item. The defence is that the sentence is stored and read by people, not that the door can tell good from bad."""
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.bind_to_request(_ITEM, rid, "x" * 20)
    assert marks.bound_request_of(_ITEM) == rid


def test_a_sentence_with_quotes_newlines_and_other_letters_round_trips_unchanged():
    rid = rr.open_request(_WORDS, _PLAIN)
    awkward = 'It builds the "circle" check,\nso that Dad’s ask cannot be dropped: café style.'
    marks.bind_to_request(_ITEM, rid, awkward)
    stored = json.loads((marks._item_dir(_ITEM) / "bound_request.json").read_text(encoding="utf-8"))
    assert stored["how"] == awkward
    assert marks.bound_request_of(_ITEM) == rid


def test_the_exit_is_gone_from_the_module():
    for name in (
        "declare_unbound",
        "UNBOUND_REASONS",
        "unbound_declarations",
        "unbound_declarations_by_reason",
    ):
        assert not hasattr(marks, name), f"{name} still exists; the skip must not be grantable"


def test_an_item_declared_unbound_before_this_change_is_not_tied_now():
    """The old declaration file may still sit in an old item's folder. It must not read as a tie."""
    rr.open_request(_WORDS, _PLAIN)
    (marks._item_dir(_ITEM) / "unbound.json").write_text(
        json.dumps({"reason": "repair", "at": 0}), encoding="utf-8"
    )
    assert marks.tie_state(_ITEM) is None
    assert doorman.his_ask_tied(_ITEM) is False


def test_tie_state_is_bound_or_nothing():
    rid = rr.open_request(_WORDS, _PLAIN)
    assert marks.tie_state(_ITEM) is None
    marks.bind_to_request(_ITEM, rid, _HOW)
    assert marks.tie_state(_ITEM) == "bound"


def test_the_command_refuses_a_tie_with_no_sentence_and_writes_nothing():
    rid = rr.open_request(_WORDS, _PLAIN)
    result = _bind(_ITEM, rid)
    assert result.exit_code != 0
    assert marks.bound_request_of(_ITEM) is None


def test_the_command_refuses_a_short_sentence_and_names_the_floor():
    rid = rr.open_request(_WORDS, _PLAIN)
    result = _bind(_ITEM, rid, "just fixing it")
    assert result.exit_code != 0
    assert "20" in result.output
    assert marks.bound_request_of(_ITEM) is None


def test_the_floor_holds_even_when_the_item_is_already_tied_to_that_ask():
    """Found by running the real door (Polya, walk-e07c328b8bed): a re-tie to the same ask used to skip the write
    and so skip the check, and a one-word sentence exited cleanly. The floor is checked before anything else."""
    rid = rr.open_request(_WORDS, _PLAIN)
    assert _bind(_ITEM, rid, _HOW).exit_code == 0
    again = _bind(_ITEM, rid, "too short")
    assert again.exit_code != 0
    assert "20" in again.output


def test_a_good_sentence_for_an_ask_that_does_not_exist_still_writes_nothing():
    result = _bind(_ITEM, 999, _HOW)
    assert result.exit_code != 0
    assert "999" in result.output
    assert marks.bound_request_of(_ITEM) is None


def test_the_command_ties_with_a_sentence_and_prints_the_sentence_back():
    rid = rr.open_request(_WORDS, _PLAIN)
    result = _bind(_ITEM, rid, _HOW)
    assert result.exit_code == 0, result.output
    assert _HOW in result.output, "the sentence is in the transcript where he can read it"
    assert marks.bound_request_of(_ITEM) == rid


def test_declare_unbound_no_longer_grants_anything_and_says_why_in_plain_words():
    rr.open_request(_WORDS, _PLAIN)
    result = CliRunner().invoke(cli, ["work-item", "declare-unbound", _ITEM, "--reason", "repair"])
    assert result.exit_code != 0
    assert not (marks._item_dir(_ITEM) / "unbound.json").exists()
    assert "bind" in result.output and "--how" in result.output
    assert marks.tie_state(_ITEM) is None
    assert doorman.his_ask_tied(_ITEM) is False


def test_the_refusal_no_longer_offers_a_way_to_stay_unbound_and_asks_for_the_sentence():
    rr.open_request(_WORDS, _PLAIN)
    text = doorman._refusal_text(_ITEM, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "declare-unbound" not in text
    assert "declared unbound" not in text
    assert "--how" in text
    assert "work-item bind" in text


def test_the_remedy_table_itself_no_longer_names_the_old_command():
    """Dekker: the rendered text could be right while the table it is built from still carries the old line."""
    assert "declare-unbound" not in doorman._HOW["his ask tied"]
    assert "--how" in doorman._HOW["his ask tied"]


def test_the_text_tells_the_writer_the_sentence_is_read_by_people():
    """A spyglass, not a judge (Tannen): it reads the real text, it does not grade what the writer will say."""
    rr.open_request(_WORDS, _PLAIN)
    text = doorman._refusal_text(_ITEM, ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "plain words" in text


def test_the_bind_line_for_each_of_his_asks_asks_for_the_sentence():
    rid = rr.open_request(_WORDS, _PLAIN)
    text = "\n".join(doorman._his_asks_section(_ITEM))
    assert f"divineos work-item bind {_ITEM} --request {rid} --how" in text


def test_the_oldest_ask_age_is_still_shown_and_the_count_of_unbound_is_not():
    rid = rr.open_request(_WORDS, _PLAIN)
    with rr._conn() as conn:
        conn.execute(
            "UPDATE requests SET opened_at = ? WHERE id = ?", (time.time() - 82 * 86400, rid)
        )
    text = "\n".join(doorman._his_asks_section(_ITEM))
    assert "82 days" in text
    assert "unbound" not in text.lower()


def test_the_pointer_line_that_replaces_an_unchanged_list_still_names_the_sentence():
    rr.open_request(_WORDS, _PLAIN)
    doorman._his_asks_section(_ITEM)
    again = "\n".join(doorman._his_asks_section(_ITEM))
    assert "unchanged" in again
    assert "--how" in again


def test_exactly_two_ways_through_remain_the_tie_and_the_counted_bypass():
    group = click.Group("root")
    register(group)
    names = {c for c in group.commands["work-item"].commands}
    assert {"bind", "bypass"} <= names
