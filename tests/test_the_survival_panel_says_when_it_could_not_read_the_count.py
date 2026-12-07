"""The survival panel says so when it could not read the count of his corrections.

2026-12-07 (Aether's cold read of #866, observation 3, and my own measurement): the line about his
corrections sat inside a bare try/except that passed, so a store with no corrections and a store that
could not be read printed the identical nothing. Run through the real function, the two texts were
equal, and a control with ten filed differed, so the probe could tell them apart.

The pairs are the point: "the unreadable case now says so" alone is satisfied by a panel that always
says it could not read, so each is paired with the readable cases that must stay exactly as Dad approved.
"""

from __future__ import annotations

import pytest

from divineos.core import andrew_correction_tracker as tracker
from divineos.core import multiplex_panels as mp
from divineos.core.multiplex_renderer import PANEL_MAX_CHARS

COULD_NOT_READ = "could not read the count of his corrections"


def _panel(monkeypatch, fn) -> str:
    monkeypatch.setattr(tracker, "integration_rate", fn)
    return mp._survival_link_panel_content()


def _none_filed():
    return {"total": 0, "integrated": 0, "open": 0, "deferred": 0, "rate": 0.0}


def _ten_filed():
    return {"total": 10, "integrated": 4, "open": 5, "deferred": 1, "rate": 0.4}


def _broken():
    raise OSError("the corrections store could not be opened")


def test_a_store_that_cannot_be_read_says_so(monkeypatch):
    assert COULD_NOT_READ in _panel(monkeypatch, _broken)


def test_the_unreadable_case_no_longer_prints_the_same_text_as_none_filed(monkeypatch):
    assert _panel(monkeypatch, _broken) != _panel(monkeypatch, _none_filed)


def test_none_filed_is_exactly_as_it_was_and_does_not_claim_it_could_not_read(monkeypatch):
    text = _panel(monkeypatch, _none_filed)
    assert COULD_NOT_READ not in text
    assert "Turned into structure" not in text  # the empty clause Dad approved


def test_a_readable_store_still_prints_the_approved_count_line(monkeypatch):
    text = _panel(monkeypatch, _ten_filed)
    assert COULD_NOT_READ not in text
    assert "Turned into structure: 4 of his 10 corrections." in text
    assert "a fix I owe and a seed, not a verdict on me" in text


def test_the_unreadable_text_stays_under_the_panel_cap(monkeypatch):
    assert len(_panel(monkeypatch, _broken)) <= PANEL_MAX_CHARS


def test_the_unreadable_text_names_no_threshold_and_no_verdict(monkeypatch):
    text = _panel(monkeypatch, _broken).lower()
    for word in ("eroding", "below 50", "failing", "behind"):
        assert word not in text


@pytest.mark.parametrize("fn", [_none_filed, _ten_filed, _broken])
def test_the_approved_opening_is_never_touched(monkeypatch, fn):
    assert _panel(monkeypatch, fn).startswith(
        "Trust keeps me well. It is how we see what is broken"
    )
