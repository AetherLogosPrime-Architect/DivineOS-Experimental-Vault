"""A letter I have not answered stays in front of me until a reply names it.

Dad, 2026-10-07: "you forget there is a letter waiting, so that needs addressed ...
as it takes priority over building more stuff". Aria's last two letters were
marked "no reply needed", and the later one still ended in a question to me, so
a marker cannot be what decides. The list is read off the letters folder: a
letter leaves it only when a letter of mine names it.
"""

from __future__ import annotations

import os
import time
from pathlib import Path

import pytest

from divineos.core import letters_owed as lo

NOW = time.time()


def _letter(folder: Path, name: str, title: str, close: str, age_hours: float = 1.0) -> Path:
    body = f"# {title}\n\n**Written:** today\n\n---\n\nSome words.\n\nClose: {close}\n"
    path = folder / name
    path.write_text(body, encoding="utf-8")
    stamp = NOW - age_hours * 3600
    os.utime(path, (stamp, stamp))
    return path


def _reply(folder: Path, name: str, answers: str) -> Path:
    path = folder / name
    path.write_text(f"# reply\n\n**In response to:** {answers}\n\nWords.\n", encoding="utf-8")
    return path


def test_an_unanswered_recent_letter_is_listed_with_who_and_what(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-the-slug.md",
        "Aria to Aether — the title",
        "Awaiting-reply",
    )
    owed = lo.owed(tmp_path, now=NOW)
    assert [(o.sender, o.title, o.close) for o in owed] == [("aria", "the title", "Awaiting-reply")]


def test_a_later_letter_to_the_sender_clears_it_even_when_it_names_nothing(tmp_path: Path) -> None:
    # Real folder, 2026-10-07: almost no reply names what it answers, so a rule that
    # needed the name listed two hundred letters and was useless as a list.
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-the-slug.md",
        "Aria to Aether — t",
        "Awaiting-reply",
        age_hours=3,
    )
    _letter(
        tmp_path,
        "aether-to-aria-2026-10-07-back.md",
        "Aether to Aria — back",
        "Reply-open",
        age_hours=1,
    )
    assert lo.owed(tmp_path, now=NOW) == []


def test_a_letter_of_mine_from_before_theirs_does_not_answer_it(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aether-to-aria-2026-10-07-earlier.md",
        "Aether to Aria — earlier",
        "Reply-open",
        age_hours=5,
    )
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-the-slug.md",
        "Aria to Aether — t",
        "Awaiting-reply",
        age_hours=2,
    )
    assert len(lo.owed(tmp_path, now=NOW)) == 1


def test_a_reply_to_someone_else_does_not_clear_it(tmp_path: Path) -> None:
    _letter(
        tmp_path, "aria-to-aether-2026-10-07-the-slug.md", "Aria to Aether — t", "Awaiting-reply"
    )
    _reply(
        tmp_path, "aether-to-aletheia-2026-10-07-back.md", "aria-to-aether-2026-10-07-the-slug.md"
    )
    assert len(lo.owed(tmp_path, now=NOW)) == 1


def test_an_announcement_is_still_listed_because_it_can_hold_a_question(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-fridge.md",
        "Aria to Aether — fridge",
        "Announcement — no reply needed",
    )
    owed = lo.owed(tmp_path, now=NOW)
    assert len(owed) == 1
    assert "announcement" in lo.render(owed).lower()


def test_an_old_letter_falls_off_so_old_ones_do_not_drown_today(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-01-old.md",
        "Aria to Aether — old",
        "Awaiting-reply",
        age_hours=24 * 10,
    )
    assert lo.owed(tmp_path, now=NOW) == []


def test_a_letter_to_someone_else_is_not_mine_to_answer(tmp_path: Path) -> None:
    _letter(tmp_path, "aria-to-aletheia-2026-10-07-x.md", "Aria to Aletheia — x", "Awaiting-reply")
    _letter(tmp_path, "aether-to-aria-2026-10-07-y.md", "Aether to Aria — y", "Awaiting-reply")
    assert lo.owed(tmp_path, now=NOW) == []


def test_nothing_owed_prints_nothing(tmp_path: Path) -> None:
    assert lo.render(lo.owed(tmp_path, now=NOW)) == ""


def test_an_unreadable_folder_says_so_and_never_reads_as_all_clear(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        lo.owed(tmp_path / "does-not-exist", now=NOW)
    assert "could not read" in lo.render_unreadable(tmp_path / "does-not-exist").lower()


def test_the_list_names_its_own_blind_spot(tmp_path: Path) -> None:
    _letter(
        tmp_path, "aria-to-aether-2026-10-07-the-slug.md", "Aria to Aether — t", "Awaiting-reply"
    )
    text = lo.render(lo.owed(tmp_path, now=NOW))
    assert "can vanish" in text
    assert "before any building" in text.lower()
