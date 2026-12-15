"""`work-item bind` works on the item the doorman opened (draft bind_works_on_the_item_the_doorman_opened).

Walk walk-4999f546ebaf. 2026-12-09: the doorman's refusal said "I have opened work item wi-X" and printed the bind
command for it; running it said "there is no open work item called wi-X". The doorman keeps its items in its own
database and bind needs a mark folder that nothing ever created (`station_marks.open_item` had no caller, though its
docstring said the doorman calls it). My first bind tests passed because they made the folder by hand. These go
through the doorman's own opening, then the real command with the id exactly as the doorman printed it.
"""

from __future__ import annotations

import shutil

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import andrew_request_repeats as rr
from divineos.core import station_marks as sm
from divineos.core import work_item_doorman as doorman

_WORDS = "please make the circle part of the structure so that it cannot be dropped"
_PLAIN = "He wants the circle built into the house so dropping it is not possible."
_OTHER_WORDS = "build what he needs without making him beg for it in the right shape"
_OTHER_PLAIN = "Anything he asks for should get the full build flow without him pushing."


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(sm, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)


def _bind(item: str, request: int):
    return CliRunner().invoke(
        cli,
        [
            "work-item",
            "bind",
            item,
            "--request",
            str(request),
            "--how",
            "tied for this test, said in plain words",
        ],
    )


def test_an_item_the_doorman_opens_can_be_bound_with_the_id_as_printed():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = doorman.open_item(trigger="src/divineos/core/a_file.py", session="s1")
    assert sm.opened(item), (
        "the doorman opened the item, so its mark folder exists from that moment"
    )
    result = _bind(item, rid)
    assert result.exit_code == 0, result.output
    assert sm.bound_request_of(item) == rid


def test_an_item_the_doorman_holds_with_no_folder_yet_binds_and_gets_its_folder():
    """Every item opened before this fix has a row and no folder."""
    rid = rr.open_request(_WORDS, _PLAIN)
    item = doorman.open_item(trigger="src/divineos/core/a_file.py", session="s1")
    shutil.rmtree(sm._item_dir(item))
    assert not sm.opened(item) and doorman.knows_item(item)
    result = _bind(item, rid)
    assert result.exit_code == 0, result.output
    assert sm.opened(item) and sm.bound_request_of(item) == rid


def test_an_id_the_doorman_never_held_is_refused_and_the_message_says_where_to_look():
    rid = rr.open_request(_WORDS, _PLAIN)
    assert not doorman.knows_item("wi-not-a-real-one")
    result = _bind("wi-not-a-real-one", rid)
    assert result.exit_code != 0
    assert "work-item status" in result.output
    assert not sm.opened("wi-not-a-real-one"), "a typo must not become an item"


def test_a_second_tie_to_a_different_ask_is_still_refused_on_a_doorman_item():
    first = rr.open_request(_WORDS, _PLAIN)
    second = rr.open_request(_OTHER_WORDS, _OTHER_PLAIN)
    item = doorman.open_item(trigger="src/divineos/core/a_file.py", session="s1")
    assert _bind(item, first).exit_code == 0
    result = _bind(item, second)
    assert result.exit_code != 0 and str(first) in result.output
    assert sm.bound_request_of(item) == first


def test_binding_never_closes_the_row_on_a_doorman_item():
    rid = rr.open_request(_WORDS, _PLAIN)
    item = doorman.open_item(trigger="src/divineos/core/a_file.py", session="s1")
    _bind(item, rid)
    assert [o.request_id for o in rr.owed()] == [rid]
