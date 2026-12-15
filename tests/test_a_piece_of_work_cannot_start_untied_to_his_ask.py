"""A piece of work cannot reach its first edit unless it is tied to one of his open asks, with one sentence on how.

2026-12-14. Dad, that afternoon: the enforcement of the build flow is the only thing to build, and if another ask of
his is not given the full flow "you will not like what happens next". The doorman already printed his open asks and
the bind line on every new piece of work, and said so in its own words: it was the WEAK half. Five of his open asks
reached 82 days that way, with no single decision that looked wrong. This is the strong half: the skip is closed.

THE SELF-GRANTED EXIT WAS REMOVED THE SAME EVENING (Dad 6:44 PM: "If you can skip it then its not working is it?").
The first version of this file also pinned `declare_unbound` (a closed list of three reasons, counted). Those tests now
pin that the skip is REFUSED, so the old behaviour is recorded as gone and not merely deleted. The new behaviour is
pinned in tests/test_the_tie_needs_a_sentence_and_has_no_exit.py.

Walk walk-ca3e18eca6fa, still pinned here:
- Pearl: four of his five asks for himself are conduct, not builds, so a tie is allowed for work that names the
  structure it builds, and the door must not become a category error for most of what he asked.
- Dijkstra: a tie is never silently re-pointed.
- Breaker: the line that calls this is the doorman's own list of required marks; a real refusal, rendered, is the test.

NOT A LOCK ON HIM OR ME: an unreadable store, or no open ask, never holds work (a gate that fails closed on a broken
store would teach going around it).
"""

from __future__ import annotations

import pytest

from divineos.core import andrew_request_repeats as rr
from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

_WORDS = "please make the circle part of the structure so that it cannot be dropped"
_PLAIN = "He wants the circle built into the house so dropping it is not possible."
_ITEM = "wi-tie-1"
_HOW = "This piece builds the structure that makes the circle impossible to drop."


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(marks, "divineos_home", lambda: tmp_path)
    marks.open_item(_ITEM)


def _age(request_id: int, days: float) -> None:
    import time

    with rr._conn() as conn:
        conn.execute(
            "UPDATE requests SET opened_at = ? WHERE id = ?",
            (time.time() - days * 86400, request_id),
        )


def test_with_one_of_his_asks_open_an_untied_item_is_not_tied():
    rr.open_request(_WORDS, _PLAIN)
    assert doorman.his_ask_tied(_ITEM) is False


def test_with_nothing_owed_nothing_is_required_of_the_item():
    assert doorman.his_ask_tied(_ITEM) is True


def test_an_unreadable_store_never_holds_the_work(monkeypatch):
    monkeypatch.setattr(rr, "owed", lambda: None)
    assert doorman.his_ask_tied(_ITEM) is True


def test_binding_to_one_of_his_asks_ties_the_item():
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.bind_to_request(_ITEM, rid, _HOW)
    assert doorman.his_ask_tied(_ITEM) is True


def test_there_is_no_longer_any_function_that_declares_work_unbound():
    """The old tests here pinned a closed list of reasons that granted a skip. That skip is the thing removed;
    it stays removed if the name is gone, whatever else changes."""
    assert not hasattr(marks, "declare_unbound")
    assert not hasattr(marks, "UNBOUND_REASONS")


def test_a_tie_is_never_silently_re_pointed():
    """The command refuses a second tie to a different ask (the first stays in force)."""
    from click.testing import CliRunner

    from divineos.cli import cli

    first = rr.open_request(_WORDS, _PLAIN)
    second = rr.open_request(
        "build what he needs without making him ask", "Anything he asks gets the flow."
    )
    run = lambda rid: CliRunner().invoke(  # noqa: E731
        cli, ["work-item", "bind", _ITEM, "--request", str(rid), "--how", _HOW]
    )
    assert run(first).exit_code == 0
    assert run(second).exit_code != 0
    assert marks.bound_request_of(_ITEM) == first


def test_the_refusal_renders_every_required_mark_in_words_and_names_the_tie():
    """Rendered through the real refusal, not read off the tables: a refusal that crashes on a mark
    with no words is a door that stops speaking, and a test reading the dicts alone never runs it."""
    assert "his ask tied" in doorman.REQUIRED_BEFORE_BUILD
    text = doorman._refusal_text(
        "wi-tie-5", ("src/a.py",), list(doorman.REQUIRED_BEFORE_BUILD), opened_now=True
    )
    for name in doorman.REQUIRED_BEFORE_BUILD:
        assert doorman._PLAIN[name] in text, f"{name!r} has no plain sentence in the refusal"
        assert doorman._HOW[name] in text, f"{name!r} has no remedy in the refusal"
    assert "work-item bind" in text and "declare-unbound" not in text


def test_the_refusal_shows_how_old_his_oldest_ask_is():
    rid = rr.open_request(_WORDS, _PLAIN)
    _age(rid, 82.0)
    text = doorman._refusal_text("wi-tie-9", ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "82 days" in text, "the age of his oldest open ask, as a number"


def test_a_conduct_ask_can_be_answered_by_naming_the_structure_it_builds():
    rid = rr.open_request(
        "speak to me like a person, not a work report",
        "He wants to be spoken to as a person.",
    )
    marks.bind_to_request(
        _ITEM, rid, "Builds the check that keeps the room speaking to him, in the house."
    )
    assert marks.bound_request_of(_ITEM) == rid
    assert doorman.his_ask_tied(_ITEM) is True


def test_the_command_that_used_to_grant_the_skip_still_exists_but_only_refuses():
    from divineos.cli.work_item_commands import register

    import click

    group = click.Group("root")
    register(group)
    names = {c for c in group.commands["work-item"].commands}
    assert {"bind", "bypass", "declare-unbound"} <= names
