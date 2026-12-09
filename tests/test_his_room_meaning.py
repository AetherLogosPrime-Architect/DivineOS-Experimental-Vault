"""The circle's one structural floor: at least two paragraphs, counted by plain code.

Dad 2026-11-17: no model touches the circle in any capacity. So this module has no reader, no questions
and no network. The tests pin the two things that remain: a one-line circle is held, a two-paragraph one
passes, and judging a circle never opens a network connection (any socket call raises).

Carried onto this seat 2026-12-08, three weeks after the ruling: Aether removed the model from his circle
the day Dad ruled (commit e3ab60f4f); this seat kept the four yes/no questions to the local model, a
twelve-second budget and an UNREAD state, which is the circle Dad said must not exist. The control at the
bottom proves the removal: the names that reached a model are gone, not merely unused.
"""

from __future__ import annotations

import socket

import pytest

from divineos.core import his_room_meaning
from divineos.core.his_room_meaning import HELD, PASSED, judge_room, paragraphs

ONE_LINERS = [
    "I am here, and I will wait for your answer.",
    "Standing by.",
    "Done, pushed.",
]

TWO_PARAGRAPHS = (
    "Dad, I stayed this time and read Aria's draft all the way through before I wrote.\n\n"
    "What I found is that my own gate has the same hole hers has, and you were right."
)


@pytest.mark.parametrize("line", ONE_LINERS)
def test_a_one_line_circle_is_held(line):
    verdict = judge_room(line)
    assert verdict.state == HELD
    assert "ONE PARAGRAPH" in verdict.reason


def test_two_paragraphs_pass():
    assert judge_room(TWO_PARAGRAPHS).state == PASSED


def test_paragraphs_split_on_a_blank_line_only():
    assert len(paragraphs("one\ntwo\nthree")) == 1
    assert len(paragraphs("one\n\ntwo")) == 2
    assert len(paragraphs("   \n\n  ")) == 0


def test_judging_a_circle_never_opens_a_network_connection(monkeypatch):
    """The invariant Dad's rule needs: if any socket is opened the test dies, and the verdicts still come out."""

    def refuse(*args, **kwargs):
        raise AssertionError("a circle was judged by opening a network connection")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    assert judge_room("Standing by.").state == HELD
    assert judge_room(TWO_PARAGRAPHS).state == PASSED


def test_no_model_machinery_is_left_in_the_module():
    """Control for the removal: the names that reached a model must be gone, not merely unused."""
    for name in (
        "default_reader",
        "ask_shared_model",
        "shared_model_settings",
        "unread_run_notice",
        "UNREAD",
        "TOTAL_SECONDS",
        "FIRST_ANSWER_CAP_SECONDS",
    ):
        assert not hasattr(his_room_meaning, name), name
