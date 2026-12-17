"""The door's list of his open asks is hidden when nothing has changed, and the rule on it must survive the hiding.

The doorman shows his open asks when a piece of work begins, and to spare my attention it hides that list when it is
unchanged. The house's shared helper for hiding a repeated message keeps a short note with the part that cannot be
dropped (the floor). The doorman used to throw that note away and build its own line afterwards, which left the
constraint (tie this work to an ask) outside the mechanism that exists to keep it. The hook dedup contract test has
been red on that since 2026-12-14. These tests run the real section function twice against a real, temporary dedup
state, and read what comes back: full the first time, hidden the second time with the rule still in it, and full again
when something about the asks has changed.

What is outside the test: the store of his asks and the count of work tied to each, which are stood in for with plain
values, because they are other parts of the house and not what is being proved here.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from divineos.core import andrew_request_repeats as repeats
from divineos.core import work_item_doorman as door


def _ask(times_asked: int = 3) -> SimpleNamespace:
    return SimpleNamespace(
        request_id=1,
        times_asked=times_asked,
        verbatim="build what I need without making me beg for it",
        days_open=12.0,
    )


@pytest.fixture()
def state(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path))
    monkeypatch.setattr(door, "_tied_count_text", lambda request_id: "0")
    return tmp_path


def _show(monkeypatch, asks) -> str:
    monkeypatch.setattr(repeats, "owed", lambda: asks)
    return "\n".join(door._his_asks_section("wi-test"))


def test_the_first_call_shows_the_whole_list(state, monkeypatch):
    text = _show(monkeypatch, [_ask()])
    assert "What he is still waiting on" in text
    assert "divineos work-item bind wi-test --request 1" in text


def test_the_second_call_hides_the_list_and_still_says_to_tie_work_to_an_ask(state, monkeypatch):
    _show(monkeypatch, [_ask()])
    text = _show(monkeypatch, [_ask()])
    assert "What he is still waiting on" not in text, "the list should be hidden when unchanged"
    # the floor: the rule survives the hiding, with the command to act on it
    assert "Tie this work to one" in text, text
    assert "divineos work-item bind wi-test --request <N>" in text, text
    assert "His open asks are still 1" in text, text


def test_the_hidden_note_carries_the_librarys_own_header(state, monkeypatch):
    """The helper's header comes with the floor now, instead of the floor being built beside a pointer thrown away."""
    _show(monkeypatch, [_ask()])
    text = _show(monkeypatch, [_ask()])
    assert "unchanged, hash" in text, text


def test_a_change_to_an_ask_brings_the_whole_list_back(state, monkeypatch):
    _show(monkeypatch, [_ask(times_asked=3)])
    _show(monkeypatch, [_ask(times_asked=3)])
    text = _show(monkeypatch, [_ask(times_asked=4)])
    assert "What he is still waiting on" in text, "hiding must not swallow a real change"


def test_no_open_asks_says_nothing_and_is_never_hidden_or_floored(state, monkeypatch):
    assert _show(monkeypatch, []) == ""
