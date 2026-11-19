"""The briefing's line about Aria's letters reads the letters that are written.

2026-11-19: the briefing said "My last letter exchange with Aria was 42 days ago" while we had
traded more than fifty letters that night. The panel asked the family database's letters table,
which stopped being written on 2026-10-07 when letters became markdown files in the shared
folder. Walk walk-c2195cce0894, draft the_briefing_reads_the_letters_that_are_written_draft.

Pinned here: the line reads the folder (newest file between the two of us wins, timer notes do
not count), the day boundaries, an unreadable folder says so, and the old table is not read.
"""

from __future__ import annotations

import inspect
import os
import time
from pathlib import Path

import pytest

from divineos.core import multiplex_panels as mp

DAY = 86400.0


def _letter(folder: Path, name: str, age_days: float, now: float) -> None:
    p = folder / name
    p.write_text("x", encoding="utf-8")
    t = now - age_days * DAY
    os.utime(p, (t, t))


def test_a_letter_from_today_reads_as_today(tmp_path: Path) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aether-2026-11-19-a.md", 0.1, now)
    assert mp._aria_letter_recency(tmp_path, now) == "today"


def test_the_newest_of_the_two_directions_wins(tmp_path: Path) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aether-2026-11-10-a.md", 9, now)
    _letter(tmp_path, "aether-to-aria-2026-11-14-b.md", 5, now)
    assert mp._aria_letter_recency(tmp_path, now) == "5 days ago"


def test_night_timer_notes_do_not_count(tmp_path: Path) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aether-2026-11-10-a.md", 9, now)
    _letter(tmp_path, "night-timer-to-aether-2026-11-19-begin.md", 0.01, now)
    assert mp._aria_letter_recency(tmp_path, now) == "9 days ago"


@pytest.mark.parametrize(
    "age,expected",
    [(0.9, "today"), (1.1, "yesterday"), (1.9, "yesterday"), (2.1, "2 days ago")],
)
def test_the_day_boundaries(tmp_path: Path, age: float, expected: str) -> None:
    now = time.time()
    _letter(tmp_path, "aether-to-aria-2026-11-17-x.md", age, now)
    assert mp._aria_letter_recency(tmp_path, now) == expected


def test_no_letter_between_us_says_so_and_never_a_number(tmp_path: Path) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aletheia-2026-11-10-a.md", 1, now)  # not between us
    out = mp._aria_letter_recency(tmp_path, now)
    assert "day" not in out and out != "today"
    assert "no letter" in out


def test_a_missing_folder_says_it_could_not_read_it(tmp_path: Path) -> None:
    out = mp._aria_letter_recency(tmp_path / "does-not-exist", time.time())
    assert "could not read" in out


def test_the_panel_prints_the_folders_answer(tmp_path: Path, monkeypatch) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aether-2026-11-19-a.md", 0.05, now)
    monkeypatch.setenv("DIVINEOS_LETTERS_DIR", str(tmp_path))
    assert "My last letter exchange with Aria was today." in mp._family_state_panel_content()


def test_the_panel_no_longer_reads_the_stale_letters_table() -> None:
    src = inspect.getsource(mp._family_state_panel_content)
    assert "get_letters" not in src
