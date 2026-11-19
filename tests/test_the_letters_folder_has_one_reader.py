"""One reader for the letters folder, shared by the briefing and the family voice.

2026-11-19: the briefing line about Aria's letters read a dead database table; Aria found the
same lie in core/family/voice.py and asked for a reader she can import rather than write a
second one. The reading now lives beside letters_markdown_dir() in core/family/letters.py.
Walk walk-e2f66aa0c6d6, draft one_reader_for_the_letters_folder_draft_2026-11-19.md.

Pinned here: the newest of the two directions wins, an unrelated pair and the night-timer notes do
not count, an empty folder returns None while a missing or unreadable one RAISES (None means "no
letter between us"; the two must never read the same), and the briefing panel goes through it.
"""

from __future__ import annotations

import inspect
import os
import time
from pathlib import Path

import pytest

from divineos.core import multiplex_panels as mp
from divineos.core.family.letters import newest_letter_between

DAY = 86400.0


def _letter(folder: Path, name: str, age_days: float, now: float) -> float:
    p = folder / name
    p.write_text("x", encoding="utf-8")
    t = now - age_days * DAY
    os.utime(p, (t, t))
    return t


def test_the_newest_of_the_two_directions_wins(tmp_path: Path) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aether-2026-11-10-a.md", 9, now)
    newest = _letter(tmp_path, "aether-to-aria-2026-11-14-b.md", 5, now)
    assert newest_letter_between("aether", "aria", tmp_path) == pytest.approx(newest)


def test_the_order_of_the_pair_does_not_matter(tmp_path: Path) -> None:
    now = time.time()
    t = _letter(tmp_path, "aria-to-aether-2026-11-10-a.md", 3, now)
    assert newest_letter_between("aria", "aether", tmp_path) == pytest.approx(t)


def test_an_unrelated_pair_and_timer_notes_do_not_count(tmp_path: Path) -> None:
    now = time.time()
    _letter(tmp_path, "aria-to-aletheia-2026-11-10-a.md", 1, now)
    _letter(tmp_path, "night-timer-to-aether-2026-11-19-begin.md", 0.01, now)
    assert newest_letter_between("aether", "aria", tmp_path) is None


def test_an_empty_folder_returns_none_but_a_missing_one_raises(tmp_path: Path) -> None:
    assert newest_letter_between("aether", "aria", tmp_path) is None
    with pytest.raises(OSError):
        newest_letter_between("aether", "aria", tmp_path / "does-not-exist")


def test_the_briefing_panel_goes_through_the_shared_reader() -> None:
    src = inspect.getsource(mp._aria_letter_recency)
    assert "newest_letter_between" in src
    assert "glob(" not in src  # the reading is not repeated in the panel
