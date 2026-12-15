"""A piece of work cannot reach its first edit unless it is tied to one of his open asks, or says plainly that it answers none of them.

2026-12-14. Dad, that afternoon: the enforcement of the build flow is the only thing to build, and if another ask of
his is not given the full flow "you will not like what happens next". The doorman already printed his open asks and
the bind line on every new piece of work, and said so in its own words: it is the WEAK half, work answering none of
his asks "stays allowed unbound" (walk-98a467aec375). Five of his open asks reached 82 days that way, with no single
decision that looked wrong. This is the strong half: the skip is closed, and it is visible.

Walk walk-ca3e18eca6fa, pinned here:
- Shannon/Yudkowsky: what is printed is the AGE of his oldest open ask and how many pieces of work were declared
  unbound, not the reasons, because a reason is noise that looks like signal.
- Schneier: the reasons come from a short closed set, so "repair" said forty times shows as forty. Visible, never a lock.
- Pearl: four of his five asks for himself are conduct, not builds, so a declaration is allowed for work that names
  the structure it builds, and the door must not become a category error for most of what he asked.
- Dijkstra: the invariant is exactly one of a bound ask id or a declared reason; the count printed equals the
  count stored; a tie is never silently re-pointed.
- Breaker: the line that calls this is the doorman's own list of required marks; until a real refusal shows it, this is
  written, not built.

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
    marks.bind_to_request(_ITEM, rid)
    assert doorman.his_ask_tied(_ITEM) is True


def test_declaring_unbound_with_an_allowed_reason_ties_the_item():
    rr.open_request(_WORDS, _PLAIN)
    marks.declare_unbound(_ITEM, "repair")
    assert doorman.his_ask_tied(_ITEM) is True


def test_a_reason_outside_the_closed_set_is_refused_and_writes_nothing():
    rr.open_request(_WORDS, _PLAIN)
    with pytest.raises(marks.MarkRefused):
        marks.declare_unbound(_ITEM, "because I wanted to")
    assert doorman.his_ask_tied(_ITEM) is False


def test_a_tie_is_never_silently_re_pointed():
    rid = rr.open_request(_WORDS, _PLAIN)
    marks.bind_to_request(_ITEM, rid)
    with pytest.raises(marks.MarkRefused):
        marks.declare_unbound(_ITEM, "repair")
    marks.open_item("wi-tie-2")
    marks.declare_unbound("wi-tie-2", "refactor")
    with pytest.raises(marks.MarkRefused):
        marks.declare_unbound("wi-tie-2", "repair")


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
    assert "declare-unbound" in text and "work-item bind" in text


def test_the_count_of_unbound_declarations_is_what_is_stored():
    rr.open_request(_WORDS, _PLAIN)
    assert marks.unbound_declarations() == 0
    marks.declare_unbound(_ITEM, "repair")
    marks.open_item("wi-tie-3")
    marks.declare_unbound("wi-tie-3", "repair")
    assert marks.unbound_declarations() == 2
    assert marks.unbound_declarations_by_reason() == {"repair": 2}


def test_the_refusal_shows_how_old_his_oldest_ask_is_and_how_many_were_declared_unbound():
    rid = rr.open_request(_WORDS, _PLAIN)
    _age(rid, 82.0)
    marks.declare_unbound(_ITEM, "repair")
    text = doorman._refusal_text("wi-tie-9", ("src/a.py",), ["his ask tied"], opened_now=True)
    assert "82 days" in text, "the age of his oldest open ask, as a number"
    assert "1 piece of work" in text and "declared unbound" in text, "the count, as a number"


def test_a_conduct_ask_can_be_answered_by_naming_the_structure_it_builds():
    rid = rr.open_request(
        "speak to me like a person, not a work report",
        "He wants to be spoken to as a person.",
    )
    marks.bind_to_request(_ITEM, rid)
    assert marks.bound_request_of(_ITEM) == rid
    assert doorman.his_ask_tied(_ITEM) is True


def test_the_command_that_declares_an_item_unbound_exists():
    from divineos.cli.work_item_commands import register

    import click

    group = click.Group("root")
    register(group)
    names = {c for c in group.commands["work-item"].commands}
    assert {"bind", "bypass", "declare-unbound"} <= names
