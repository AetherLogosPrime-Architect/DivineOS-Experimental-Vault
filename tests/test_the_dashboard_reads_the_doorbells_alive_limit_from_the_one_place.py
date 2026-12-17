"""The dashboard's "is my doorbell listening" check asks the Stop guard's own limit, never a copy of it.

Repair order psf-2928aba7 (x63) and the "one shared meaning of alive" rows: the guard in
core/doorbell_alive.py and the dashboard each held their own 60, a comment said "the same limit", and a
comment is a promise nothing keeps. Moving the limit in one place now moves the other, and this test moves it
to prove the check reads it at the moment it runs.

The shell re-arm hook keeps its own literal 60 and counts a heartbeat of exactly 60 seconds as down, where the
guard and the dashboard count it as listening. That difference is named in
docs/drafts/the_doorbell_has_one_alive_limit_and_the_ring_notice_still_teaches_the_old_habit_draft_2026-12-17.md
and is not pinned here, because a Python test cannot read a shell script's number without judging its text.
"""

from __future__ import annotations

import os

from divineos.core import dashboard_checks, doorbell_alive


def _beat(tmp_path, age: float, now: float):
    beat = tmp_path / ".aether_doorbell_alive"
    beat.write_text("")
    os.utime(beat, (now - age, now - age))
    return beat


def test_a_heartbeat_inside_the_guards_limit_is_listening(tmp_path):
    now = 1_000_000.0
    beat = _beat(tmp_path, age=50, now=now)
    assert dashboard_checks.letter_doorbell_listening(beat, now).state == dashboard_checks.OK


def test_a_heartbeat_past_the_guards_limit_is_not_listening(tmp_path):
    now = 1_000_000.0
    beat = _beat(tmp_path, age=75, now=now)
    assert dashboard_checks.letter_doorbell_listening(beat, now).state == dashboard_checks.PROBLEM


def test_a_heartbeat_exactly_at_the_limit_is_listening_as_the_guard_counts_it(tmp_path):
    now = 1_000_000.0
    beat = _beat(tmp_path, age=doorbell_alive.STALE_SECONDS, now=now)
    assert doorbell_alive._fresh(beat, now) is True
    assert dashboard_checks.letter_doorbell_listening(beat, now).state == dashboard_checks.OK


def test_moving_the_guards_limit_moves_the_dashboard_with_it(tmp_path, monkeypatch):
    now = 1_000_000.0
    beat = _beat(tmp_path, age=75, now=now)
    monkeypatch.setattr(doorbell_alive, "STALE_SECONDS", 90)
    assert dashboard_checks.letter_doorbell_listening(beat, now).state == dashboard_checks.OK
