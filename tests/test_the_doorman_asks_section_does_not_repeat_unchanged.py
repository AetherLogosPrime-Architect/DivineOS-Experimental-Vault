"""The doorman's list of his open asks does not repeat unchanged in front of me (2026-12-14, walk-170f76bca50f).

Aria's section (carried from her 2026-12-09 commit) puts his open asks beside the bind command at the start of
every piece of work. His own rule of 2026-10-04: nothing repeats in front of me unchanged, or it becomes wallpaper,
and an unchanged thing may come again after a while. The house already has the tool (context_dedup.should_emit,
one-hour window), so the section goes through it: full when new or changed, one pointer line otherwise. The pointer
carries the count and how long the oldest has been open, because "unchanged" in my frame is not "resolved" in his.

These use the real stores (the conftest gives every test its own home) and the real dedup, with its memory in a
temporary folder.
"""

from __future__ import annotations

import pytest

from divineos.core import andrew_request_repeats as repeats
from divineos.core import context_dedup
from divineos.core.work_item_doorman import _his_asks_section


@pytest.fixture(autouse=True)
def _own_dedup_memory(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))


def _open(n: int) -> list[int]:
    ids = []
    for i in range(n):
        ids.append(
            repeats.open_request(
                f"fixture words he said number {i} in his own voice",
                f"fixture request number {i} about the thing he wants done",
            )
        )
    return ids


def _text(item_id: str = "wi-aaa") -> str:
    return "\n".join(_his_asks_section(item_id))


class TestShownInFullThenAsAPointer:
    def test_the_first_showing_is_in_full(self) -> None:
        _open(2)
        out = _text()
        assert out.count("his words:") == 2
        assert "divineos work-item bind wi-aaa --request" in out

    def test_the_same_list_again_inside_the_window_is_one_pointer_line(self) -> None:
        _open(2)
        _text()
        second = _text()
        assert "his words:" not in second
        assert "unchanged" in second
        assert "2" in second  # the count
        assert "divineos asks" in second
        assert len([ln for ln in second.splitlines() if ln.strip()]) <= 2

    def test_the_pointer_carries_how_long_the_oldest_has_been_open(self) -> None:
        # unchanged in my frame must never read as resolved in his
        _open(1)
        _text()
        second = _text()
        assert "days" in second and "open" in second

    def test_the_pointer_still_names_this_pieces_bind_command(self) -> None:
        _open(1)
        _text("wi-first")
        second = _text("wi-second")
        assert "wi-second" in second and "work-item bind" in second


class TestAnyChangeShowsItInFull:
    def test_a_new_row_shows_in_full(self) -> None:
        _open(1)
        _text()
        repeats.open_request(
            "a brand new thing he asked for today", "fixture brand new request filed today"
        )
        assert "his words:" in _text()

    def test_a_repeat_counted_shows_in_full(self) -> None:
        ids = _open(1)
        _text()
        repeats.record_repeat(ids[0], "he asked for the same thing again in his own words")
        assert "his words:" in _text()

    def test_after_the_window_it_comes_again_in_full(self, monkeypatch) -> None:
        _open(1)
        _text()
        monkeypatch.setattr(context_dedup, "_TTL_SECONDS", 0)
        assert "his words:" in _text()


class TestNeverHidesWhatItCouldNotRead:
    def test_an_unreadable_store_says_so_every_time(self, monkeypatch) -> None:
        monkeypatch.setattr(repeats, "owed", lambda: None)
        first, second = _text(), _text()
        assert "could not be read" in first and "could not be read" in second

    def test_a_store_that_raises_says_so_every_time(self, monkeypatch) -> None:
        def boom() -> None:
            raise RuntimeError("fixture: the store raised")

        monkeypatch.setattr(repeats, "owed", boom)
        first, second = _text(), _text()
        assert "could not be read" in first and "could not be read" in second

    def test_no_open_asks_prints_nothing_both_times(self) -> None:
        assert _his_asks_section("wi-aaa") == [] and _his_asks_section("wi-aaa") == []
