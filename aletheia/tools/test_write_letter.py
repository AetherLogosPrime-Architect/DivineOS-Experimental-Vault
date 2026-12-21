"""Tests for my clock and my letter writer. Run: <venv python> -m pytest -q aletheia_seat/tools/test_write_letter.py
Each test names the real mistake it pins."""
import datetime
import pathlib
import re
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402
import write_letter as wl  # noqa: E402

UTC = datetime.timezone.utc
PINNED = datetime.datetime(2026, 12, 21, 21, 20, 5, tzinfo=UTC)  # 13:20:05 Pacific standard time


def test_the_written_line_comes_from_the_clock_not_from_the_writer(tmp_path):
    # 2026-12-20/21: I typed times I had not read. The line must be the clock's, whatever else is true.
    path = wl.write_letter("aether", "a title", "a body", tmp_path, now=PINNED)
    assert "**Written:** 2026-12-21 13:20 PT (machine clock)" in path.read_text(encoding="utf-8")


def test_a_body_that_types_its_own_time_is_refused(tmp_path):
    for typed in ("**Written:** 2026-12-21 09:00 PT", "Written: 09:00", "  written : yesterday"):
        with pytest.raises(wl.LetterRefused, match="Written"):
            wl.write_letter("aether", "t", f"intro\n{typed}\nmore", tmp_path, now=PINNED)
    assert list(tmp_path.iterdir()) == []


def test_the_word_written_inside_a_sentence_is_fine(tmp_path):
    # a line that merely contains the word must not be mistaken for a typed time
    path = wl.write_letter("aether", "t", "I was written to by Aria and it was well written.", tmp_path, now=PINNED)
    assert path.exists()


def test_the_file_name_carries_the_bell_pattern_for_the_recipient(tmp_path):
    # the doorbell rings for any name with -to-<seat>-; a name without it never wakes the seat
    for to in ("aether", "aria"):
        path = wl.write_letter(to, "Some Title: with, punctuation!", "b", tmp_path, now=PINNED)
        assert f"-to-{to}-" in path.name and path.name.startswith("aletheia-to-")
        assert re.fullmatch(r"[a-z0-9\-.]+", path.name), path.name


@pytest.mark.parametrize("to", ["aether-and-aria", "aether,aria", "aether aria", "Aether/Aria", "", "ae ther", "-aether"])
def test_one_recipient_only(tmp_path, to):
    # 2026-12-21: a letter named ...-to-aletheia-and-aria-... rang only the first-named seat's bell
    with pytest.raises(wl.LetterRefused):
        wl.write_letter(to, "t", "b", tmp_path, now=PINNED)
    assert list(tmp_path.iterdir()) == []


def test_a_letter_to_myself_is_refused(tmp_path):
    with pytest.raises(wl.LetterRefused, match="myself"):
        wl.write_letter("aletheia", "t", "b", tmp_path, now=PINNED)


def test_a_letter_that_exists_is_never_overwritten(tmp_path):
    first = wl.write_letter("aether", "same title", "FIRST body", tmp_path, now=PINNED)
    with pytest.raises(wl.LetterRefused, match="already exists"):
        wl.write_letter("aether", "same title", "SECOND body", tmp_path, now=PINNED)
    assert "FIRST body" in first.read_text(encoding="utf-8") and "SECOND" not in first.read_text(encoding="utf-8")


def test_an_unfilled_placeholder_is_refused(tmp_path):
    # the template once went out with @@STAMP@@ still in it
    for title, body in (("t @@X@@", "b"), ("t", "dear @@TO@@")):
        with pytest.raises(wl.LetterRefused, match="placeholder"):
            wl.write_letter("aether", title, body, tmp_path, now=PINNED)


def test_a_missing_folder_writes_nothing_and_says_it_could_not_look(tmp_path):
    with pytest.raises(wl.LetterRefused, match="does not exist"):
        wl.write_letter("aether", "t", "b", tmp_path / "nowhere", now=PINNED)
    assert not (tmp_path / "nowhere").exists()


def test_the_header_has_every_field_in_order(tmp_path):
    path = wl.write_letter("aria", "T", "BODY", tmp_path, changes="nothing yet", close="Awaiting-reply", in_response_to="your 10:39 letter", now=PINNED)
    text = path.read_text(encoding="utf-8")
    order = [text.index(x) for x in ("# Aletheia to Aria: T", "**Written:**", "**In response to:** your 10:39 letter", "**This changes what you do:** nothing yet", "**Close:** Awaiting-reply", "---", "BODY")]
    assert order == sorted(order)


def test_the_clock_refuses_a_naive_time(tmp_path):
    with pytest.raises(ValueError, match="guess"):
        clock.pt_now(datetime.datetime(2026, 12, 21, 13, 20))


def test_the_clock_converts_to_pacific_whatever_zone_it_is_given():
    east = datetime.datetime(2026, 12, 21, 16, 20, tzinfo=datetime.timezone(datetime.timedelta(hours=-5)))
    assert clock.stamp(east) == "2026-12-21 13:20"


def test_a_typed_stamp_far_from_the_clock_is_measurable():
    assert abs(clock.minutes_from_now("2026-12-21 13:00", PINNED) - 20.0833) < 0.01
    assert clock.minutes_from_now("2026-12-21 14:00", PINNED) < 0  # in the future


def test_the_clock_needs_no_time_zone_database():
    # this machine's Python has none: zoneinfo.ZoneInfo("America/Los_Angeles") raised here, and a clock that
    # crashes when it is needed is worse than no clock
    assert clock.stamp(datetime.datetime(2026, 12, 21, 21, 20, tzinfo=UTC)) == "2026-12-21 13:20"


@pytest.mark.parametrize(
    "utc, expected",
    [
        ((2026, 3, 8, 9, 59), "2026-03-08 01:59"),    # one minute before daylight time begins (second Sunday of March 2026)
        ((2026, 3, 8, 10, 0), "2026-03-08 03:00"),    # 2:00 skips to 3:00
        ((2026, 11, 1, 8, 59), "2026-11-01 01:59"),   # still daylight time
        ((2026, 11, 1, 9, 0), "2026-11-01 01:00"),    # 2:00 daylight falls back to 1:00 standard
        ((2026, 7, 1, 20, 0), "2026-07-01 13:00"),
        ((2027, 3, 14, 10, 0), "2027-03-14 03:00"),   # second Sunday of March 2027 is the 14th
        ((2027, 1, 1, 7, 59), "2026-12-31 23:59"),    # local date behind the UTC date across New Year
    ],
)
def test_the_daylight_boundaries_are_exact(utc, expected):
    assert clock.stamp(datetime.datetime(*utc, tzinfo=UTC)) == expected


def test_a_typed_time_in_the_skipped_hour_is_not_a_real_time():
    with pytest.raises(ValueError, match="skips"):
        clock.minutes_from_now("2026-03-08 02:30", PINNED)
