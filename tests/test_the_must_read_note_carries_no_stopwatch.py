"""The must-read note for a check that did not run stops carrying a stopwatch reading.

Why (Dad 2026-12-02: fix the gate that keeps spamming me; walk-e6142c7f6e64): the note was built from each
failed check's raw error text, and for a check cut at its time budget that text carries a number that changes
on every call. `require_read` identifies a note by a hash of its full text, so a changed number made the same
failure look new and armed a fresh note. Measured over 24 hours: 16 notes, only 6 distinct sets of failed
checks, and every note within a set identical once the number was ignored. No test had ever exercised
`_arm_must_read_for_errors` (searched 2026-12-02), so the arming path was untested until this file.

These tests run the REAL creation sites in `hook_router.dispatch` with tiny budgets, not hand-built outcomes,
so they fail today for the right reason (the bytes differ) and pass only when the note is stable.
"""

import re
import time
from pathlib import Path

import pytest

from divineos.core import hook_router as hr
from divineos.core import must_read as mr


@pytest.fixture(autouse=True)
def _own_log(tmp_path, monkeypatch):
    """Keep the router's fires log out of the real one."""
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "hook_fires.jsonl"))


def _slow(_payload):
    time.sleep(0.6)  # far past any budget below; abandoned in a daemon thread, as in production
    return None


def _quick(_payload):
    return None


def _boom(_payload):
    raise ValueError("boom 123")


def _note_for(monkeypatch, surfaces, budget: float) -> tuple[str, Path]:
    """Dispatch a fake Stop with `surfaces`, arm the must-read, and return (note text, its path)."""
    monkeypatch.setitem(hr._REGISTRY, "Stop", list(surfaces))
    result = hr.dispatch("Stop", {}, surface_budget=budget, event_budget=budget)
    hr._arm_must_read_for_errors(result, "Stop")
    items, error = mr.pending()
    assert error is None and items, (
        "no must-read was armed: the check cannot tell a failed run from a quiet one"
    )
    item = items[-1]
    return item.path.read_text(encoding="utf-8"), item.path


SET = [("slow_one", _slow), ("later_a", _quick), ("later_b", _quick)]


def test_the_same_failure_with_different_elapsed_numbers_is_the_same_note(monkeypatch):
    first, first_path = _note_for(monkeypatch, SET, 0.08)
    second, second_path = _note_for(monkeypatch, SET, 0.09)
    assert first == second, "the note changed with the stopwatch, so the same failure re-arms"
    assert first_path == second_path, (
        "an unread identical note must be the same note, not a new file"
    )


def test_an_identical_failure_is_quiet_once_the_note_has_been_read(monkeypatch):
    _, path = _note_for(monkeypatch, SET, 0.08)
    mr.mark_read(path)
    monkeypatch.setitem(hr._REGISTRY, "Stop", list(SET))
    result = hr.dispatch("Stop", {}, surface_budget=0.095, event_budget=0.095)
    hr._arm_must_read_for_errors(result, "Stop")
    items, error = mr.pending()
    assert error is None
    assert items == [], "a failure already read armed a second note"


def test_a_check_that_overran_or_was_not_reached_is_named_without_any_number(monkeypatch):
    text, _ = _note_for(monkeypatch, SET, 0.08)
    assert "slow_one" in text and "later_a" in text and "later_b" in text, (
        "a failed check was not named"
    )
    assert not re.search(r"\d", text), "the note still carries a number"


def test_the_set_is_the_same_whatever_order_the_checks_ran_in(monkeypatch):
    forward = [("slow_one", _slow), ("later_a", _quick), ("later_b", _quick)]
    shuffled = [("slow_one", _slow), ("later_b", _quick), ("later_a", _quick)]
    first, first_path = _note_for(monkeypatch, forward, 0.08)
    second, second_path = _note_for(monkeypatch, shuffled, 0.08)
    assert first == second, "the same set in a different order is a different note"
    assert first_path == second_path


def test_a_raised_error_keeps_its_real_message(monkeypatch):
    text, _ = _note_for(monkeypatch, [("breaks", _boom), ("after", _quick)], 1.0)
    assert "ValueError: boom 123" in text, "an error message is information and must not be dropped"


def test_a_check_with_no_kind_falls_back_to_its_raw_error_never_to_blank():
    """An outcome built by a surface that declares its own failure has no kind: it must stay loud."""
    outcome = hr.SurfaceOutcome(
        name="self_declared", error="custom failure 42", state="could-not-run"
    )
    result = hr.RouterResult(event="Stop", ran=[outcome])
    hr._arm_must_read_for_errors(result, "Stop")
    items, error = mr.pending()
    assert error is None and items
    assert "custom failure 42" in items[-1].path.read_text(encoding="utf-8")
