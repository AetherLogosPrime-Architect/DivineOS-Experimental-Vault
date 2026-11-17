"""The start-of-turn line that says the circle check has been coming back unread (walk-11378685023a).

It reports and refuses nothing. An unreadable log is could-not-run, never the same value as a healthy gate.
"""

from __future__ import annotations

from divineos.core import hold_log
from divineos.core import hook_surfaces as hs
from divineos.core.hook_router import registered


def _rows(passed, unread):
    row = lambda o: {"hold": "room", "outcome": o, "at": "2026-11-16T22:00:00Z"}  # noqa: E731
    return [row("passed")] * passed + [row("unread")] * unread


def test_the_surface_speaks_when_the_check_has_been_coming_back_unread(monkeypatch):
    monkeypatch.setattr(hold_log, "read_all", lambda: _rows(15, 4))
    out = hs.room_unread_surface({})
    assert out.state == "spoke" and "4 of the last 19" in out.output
    assert out.refused is False


def test_the_surface_is_quiet_when_the_gate_is_reading(monkeypatch):
    monkeypatch.setattr(hold_log, "read_all", lambda: _rows(19, 1))
    assert hs.room_unread_surface({}).state == "nothing-to-say"


def test_an_unreadable_log_is_could_not_run_not_a_healthy_gate(monkeypatch):
    def broken():
        raise ValueError("the log is damaged")

    monkeypatch.setattr(hold_log, "read_all", broken)
    out = hs.room_unread_surface({})
    assert out.state == "could-not-run" and "damaged" in (out.error or "")
    assert out.refused is False


def test_the_surface_is_registered_for_the_start_of_a_turn():
    hs.install()
    assert "room_unread" in registered("UserPromptSubmit")
