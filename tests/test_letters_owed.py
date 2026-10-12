"""A letter I have not answered stays in front of me until I have written back.

Dad, 2026-10-07: "you forget there is a letter waiting, so that needs addressed ...
as it takes priority over building more stuff". Aria's last two letters were
marked "no reply needed", and the later one still ended in a question to me, so
a marker cannot be what decides. The list is read off the letters folder: a
letter leaves it only when I have written to its sender after it arrived. A
first version needed a reply to NAME the letter and listed two hundred letters
on the real folder, because almost no reply names what it answers.

The tray runs in both seats' windows, so every claim here is tested as each seat
(Aria's cold read, 2026-10-07: a fixed name would have shown her her own outbox
as homework).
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


def test_an_unanswered_recent_letter_is_listed_with_who_and_what(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-the-slug.md",
        "Aria to Aether — the title",
        "Awaiting-reply",
    )
    owed = lo.owed(tmp_path, "aether", now=NOW)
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
    assert lo.owed(tmp_path, "aether", now=NOW) == []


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
    assert len(lo.owed(tmp_path, "aether", now=NOW)) == 1


def test_a_letter_to_someone_else_does_not_clear_it(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-the-slug.md",
        "Aria to Aether — t",
        "Awaiting-reply",
        age_hours=3,
    )
    _letter(
        tmp_path,
        "aether-to-aletheia-2026-10-07-back.md",
        "Aether to Aletheia — back",
        "Reply-open",
        age_hours=1,
    )
    assert len(lo.owed(tmp_path, "aether", now=NOW)) == 1


def test_an_announcement_is_still_listed_because_it_can_hold_a_question(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-07-fridge.md",
        "Aria to Aether — fridge",
        "Announcement — no reply needed",
    )
    owed = lo.owed(tmp_path, "aether", now=NOW)
    assert len(owed) == 1
    assert "announcement" in lo.render(owed).lower()


def test_a_note_from_the_timer_is_not_a_letter_i_can_owe_an_answer_to(tmp_path: Path) -> None:
    """The 6am timer's note asks something of me but cannot be written back to, so listing
    it would keep it on the list for the whole window with no way to clear it."""
    _letter(
        tmp_path,
        "night-timer-to-aether-2026-10-13-the-window-has-ended-write-his-morning-board.md",
        "The night window has ended",
        "Awaiting-reply",
    )
    # Control: a real letter in the same folder is still listed, so the empty result is
    # the notice being skipped and not the folder being unreadable.
    _letter(tmp_path, "aria-to-aether-2026-10-13-hello.md", "Aria to Aether — hello", "Reply-open")
    owed = lo.owed(tmp_path, "aether", now=NOW)
    assert [o.sender for o in owed] == ["aria"]


def test_an_old_letter_falls_off_so_old_ones_do_not_drown_today(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-01-old.md",
        "Aria to Aether — old",
        "Awaiting-reply",
        age_hours=24 * 10,
    )
    assert lo.owed(tmp_path, "aether", now=NOW) == []


def test_a_letter_to_someone_else_is_not_mine_to_answer(tmp_path: Path) -> None:
    _letter(tmp_path, "aria-to-aletheia-2026-10-07-x.md", "Aria to Aletheia — x", "Awaiting-reply")
    _letter(tmp_path, "aether-to-aria-2026-10-07-y.md", "Aether to Aria — y", "Awaiting-reply")
    assert lo.owed(tmp_path, "aether", now=NOW) == []


def test_nothing_owed_prints_nothing(tmp_path: Path) -> None:
    assert lo.render(lo.owed(tmp_path, "aether", now=NOW)) == ""


def test_an_unreadable_folder_says_so_and_never_reads_as_all_clear(tmp_path: Path) -> None:
    with pytest.raises(OSError):
        lo.owed(tmp_path / "does-not-exist", "aether", now=NOW)
    assert "could not read" in lo.render_unreadable(tmp_path / "does-not-exist").lower()


def test_the_list_names_its_own_blind_spot(tmp_path: Path) -> None:
    _letter(
        tmp_path, "aria-to-aether-2026-10-07-the-slug.md", "Aria to Aether — t", "Awaiting-reply"
    )
    text = lo.render(lo.owed(tmp_path, "aether", now=NOW))
    assert "can vanish" in text
    assert "before any building" in text.lower()


# ---- Aria's cold read, 2026-10-07: the tray runs in both windows -------------


def _two_way_folder(folder: Path) -> None:
    """Aria wrote to me; I have not answered. I also wrote to her; she has not answered."""
    _letter(
        folder,
        "aria-to-aether-2026-10-07-her-question.md",
        "Aria to Aether — her question",
        "Awaiting-reply",
        age_hours=2,
    )
    _letter(
        folder,
        "aether-to-aria-2026-10-06-my-question.md",
        "Aether to Aria — my question",
        "Awaiting-reply",
        age_hours=30,
    )


def test_run_as_aria_it_lists_what_aria_owes_and_never_her_own_outbox(tmp_path: Path) -> None:
    # As written first, `_ME = "aether"` was a constant, so in Aria's window this
    # listed the letters she wrote to me as homework.
    _two_way_folder(tmp_path)
    as_aria = lo.owed(tmp_path, "aria", now=NOW)
    assert [o.filename for o in as_aria] == []  # nothing is addressed to her unanswered by her
    as_aether = lo.owed(tmp_path, "aether", now=NOW)
    assert [o.filename for o in as_aether] == ["aria-to-aether-2026-10-07-her-question.md"]


def test_each_seat_sees_only_letters_sent_to_it(tmp_path: Path) -> None:
    _letter(
        tmp_path,
        "aether-to-aria-2026-10-07-for-her.md",
        "Aether to Aria — for her",
        "Awaiting-reply",
    )
    as_aria = lo.owed(tmp_path, "aria", now=NOW)
    assert [o.sender for o in as_aria] == ["aether"]
    assert lo.owed(tmp_path, "aether", now=NOW) == []


@pytest.mark.parametrize(
    "home_name, seat",
    [(".divineos", "aether"), (".divineos-aria", "aria")],
)
def test_the_seat_is_read_from_the_checkouts_home_folder(home_name: str, seat: str) -> None:
    assert lo.seat_of(home_name) == seat


def test_a_home_nobody_has_heard_of_is_unknown_and_never_guessed() -> None:
    assert lo.seat_of("divineos_home") is None
    assert "cannot tell" in lo.render_unknown_seat("divineos_home").lower()


def test_a_letter_touched_after_my_reply_shows_as_owed_again_the_safe_direction(
    tmp_path: Path,
) -> None:
    # The clock is the file's modified time, and a sync or an appended block moves
    # it. A re-touched incoming letter reads as newer than my reply and is listed
    # again: an over-count, never a false clear. Pinned so the direction of the
    # error stays known, since the tray's claim rests on a clock it cannot check.
    _letter(
        tmp_path,
        "aether-to-aria-2026-10-07-my-reply.md",
        "Aether to Aria — reply",
        "Reply-open",
        age_hours=5,
    )
    _letter(
        tmp_path,
        "aria-to-aether-2026-10-06-old-letter-re-touched.md",
        "Aria to Aether — re-touched",
        "Awaiting-reply",
        age_hours=1,
    )
    assert len(lo.owed(tmp_path, "aether", now=NOW)) == 1
