"""A letter's Written line is checked against the machine clock, and the writer is told when it is off.

2026-12-16 night: both seats put a time on the Written line of letters to each other and labelled it "read from the clock".
It was typed. Aether did it three times in a few hours (1:10 AM when the machine said 12:18; 12:40 when it said 12:33; two
earlier ones), Aria once. "Read it, do not write it" is a resolution, so this is the structure: a PostToolUse check that reads
one field and does arithmetic on two times. It judges nobody's words and blocks nothing.

Every test of the arithmetic passes `now` in. None depends on the hour it runs (a falsifier that went red by the clock,
2026-09-12). The surface tests write a real file in a throwaway letters folder and call the real surface, and they check
that it is registered where the router's PostToolUse lane runs (walk-beafbacd7b58, Breaker: name the line that calls this).

CARRIED to Aria's seat by hand on 2026-12-17 from Aether's 757c5233c, unchanged (walk-b14bb2cc8c99).
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pytest

from divineos.core import hook_router as hr
from divineos.core import hook_surfaces as hs
from divineos.core import letter_clock as lc

NOW = datetime(2026, 12, 17, 0, 33)  # 12:33 AM, a Thursday, machine local time


def _letter(written: str) -> str:
    return f"# A letter\n\n**Written:** {written}\n**In response to:** nothing\n\n---\n\nbody\n"


def test_a_stamp_forty_minutes_ahead_is_flagged_and_names_both_times():
    out = lc.stamp_problem(_letter("2026-12-17, 1:13 AM Pacific"), NOW)
    assert out is not None
    assert "1:13 AM" in out and "12:33 AM" in out


def test_the_slack_is_ten_minutes():
    # 12:40 written against 12:33 on the machine is seven minutes: silent. 12:50 is seventeen: flagged.
    assert lc.stamp_problem(_letter("2026-12-17, 12:40 AM Pacific"), NOW) is None
    assert lc.stamp_problem(_letter("2026-12-17, 12:50 AM Pacific"), NOW) is not None


def test_a_stamp_within_ten_minutes_is_silent():
    assert lc.stamp_problem(_letter("2026-12-17, 12:33 AM Pacific"), NOW) is None
    assert lc.stamp_problem(_letter("2026-12-17, about 12:27 AM Pacific"), NOW) is None


def test_a_stamp_on_the_wrong_day_is_flagged():
    out = lc.stamp_problem(_letter("2026-12-16, 12:33 AM Pacific"), NOW)
    assert out is not None and "2026-12-16" in out and "2026-12-17" in out


def test_the_printed_line_carries_the_machine_time_so_the_fix_is_a_copy():
    out = lc.stamp_problem(_letter("2026-12-17, 1:13 AM Pacific"), NOW)
    assert out is not None
    assert "12:33 AM" in out


def test_a_header_with_no_readable_time_is_silent_and_says_it_could_not_read():
    assert lc.stamp_problem(_letter("2026-12-17, late evening"), NOW) is None
    assert lc.stamp_state(_letter("2026-12-17, late evening"), NOW) == "could-not-read"


def test_a_letter_with_no_written_line_is_not_judged():
    assert lc.stamp_problem("# A note\n\nno header here\n", NOW) is None
    assert lc.stamp_state("# A note\n\nno header here\n", NOW) == "no-written-line"


def test_the_states_are_four_and_distinct():
    assert lc.stamp_state(_letter("2026-12-17, 12:33 AM Pacific"), NOW) == "ok"
    assert lc.stamp_state(_letter("2026-12-17, 3:00 AM Pacific"), NOW) == "off"


def test_noon_midnight_and_a_twenty_four_hour_stamp_are_read_right():
    noon = datetime(2026, 12, 17, 12, 5)
    assert lc.stamp_problem(_letter("2026-12-17, 12:05 PM Pacific"), noon) is None
    assert (
        lc.stamp_problem(_letter("2026-12-17, 12:05 AM Pacific"), noon) is not None
    )  # twelve hours off
    assert (
        lc.stamp_problem(_letter("2026-12-17, 13:05 Pacific"), noon) is not None
    )  # a bare 24-hour stamp, an hour ahead
    assert (
        lc.stamp_problem(_letter("2026-12-17, 12:08 Pacific"), noon) is None
    )  # a bare stamp inside the slack


def test_the_first_time_on_the_line_is_the_stamp_not_a_later_one():
    line = "2026-12-17, 12:33 AM Pacific (I first wrote 1:10 without reading it)"
    assert lc.stamp_problem(_letter(line), NOW) is None


def test_a_stamp_that_names_utc_is_compared_in_utc():
    as_utc = NOW.astimezone(timezone.utc)
    stamp = f"{as_utc:%Y-%m-%d}, {as_utc:%H:%M} UTC"
    assert lc.stamp_problem(_letter(stamp), NOW) is None
    assert (
        lc.stamp_problem(
            _letter(f"{as_utc:%Y-%m-%d}, {(as_utc.hour + 1) % 24:02d}:{as_utc.minute:02d} UTC"), NOW
        )
        is not None
    )


# --- Aria's two edges, read cold at 134299a9f (2026-12-17) ----------------------------------------------------------


def test_a_utc_note_beside_a_local_stamp_does_not_make_it_a_utc_stamp():
    """`1:07 AM Pacific (09:07 UTC)` is a local stamp with a helpful UTC half. Read as UTC it was eight hours off, and the
    lesson would be to stop writing the UTC half. The zone counts only when it follows the first time itself."""
    now = datetime(2026, 12, 17, 1, 7)
    assert lc.stamp_problem(_letter("2026-12-17, 1:07 AM Pacific (09:07 UTC)"), now) is None
    assert lc.stamp_state(_letter("2026-12-17, 1:07 AM Pacific (09:07 UTC)"), now) == "ok"


def test_a_stamp_that_really_names_utc_right_after_the_time_is_still_read_in_utc():
    as_utc = NOW.astimezone(timezone.utc)
    stamp = f"{as_utc:%Y-%m-%d}, {as_utc:%H:%M} UTC (that is 12:33 AM here)"
    assert lc.stamp_problem(_letter(stamp), NOW) is None


def test_with_no_date_an_honest_stamp_across_midnight_is_not_a_day_off():
    """A stamp of 11:58 PM with no date, checked at 12:03 AM the next day, is five minutes old, not twenty-three hours."""
    after_midnight = datetime(2026, 12, 17, 0, 3)
    assert lc.stamp_problem(_letter("11:58 PM Pacific"), after_midnight) is None
    # and the other way round: 12:03 AM with no date, checked at 11:58 PM the day before, is five minutes ahead
    before_midnight = datetime(2026, 12, 16, 23, 58)
    assert lc.stamp_problem(_letter("12:03 AM Pacific"), before_midnight) is None


def test_with_no_date_a_stamp_far_from_the_machine_is_still_flagged():
    assert lc.stamp_problem(_letter("3:45 AM Pacific"), NOW) is not None


# --- the surface: a real file, the real function, and where it is registered ----------------------------------------


@pytest.fixture
def letters(tmp_path: Path) -> Path:
    folder = tmp_path / "letters"
    folder.mkdir()
    return folder


def _payload(path: Path, tool: str = "Write") -> dict:
    return {"tool_name": tool, "tool_input": {"file_path": str(path)}}


def test_the_surface_speaks_on_a_real_letter_with_a_stamp_far_from_the_machine(letters: Path):
    path = letters / "aether-to-aria-test.md"
    far = datetime.now().replace(
        year=2000
    )  # a date that cannot be today, so no clock is needed to know it is off
    path.write_text(_letter(f"{far:%Y-%m-%d}, 1:13 AM Pacific"), encoding="utf-8")
    out = hs.letter_clock_surface(_payload(path))
    assert out is not None and out.state == "spoke" and "2000" in out.output


def test_the_surface_says_nothing_to_say_on_a_letter_with_no_time(letters: Path):
    path = letters / "aether-to-aria-test.md"
    path.write_text(_letter("late evening"), encoding="utf-8")
    out = hs.letter_clock_surface(_payload(path))
    assert out is not None and out.state == "nothing-to-say" and not out.output


def test_the_surface_leaves_a_file_outside_a_letters_folder_alone(tmp_path: Path):
    path = tmp_path / "notes" / "a.md"
    path.parent.mkdir()
    path.write_text(_letter("1999-01-01, 1:13 AM Pacific"), encoding="utf-8")
    assert hs.letter_clock_surface(_payload(path)) is None


def test_the_surface_leaves_a_read_alone(letters: Path):
    path = letters / "aria-to-aether-test.md"
    path.write_text(_letter("1999-01-01, 1:13 AM Pacific"), encoding="utf-8")
    assert hs.letter_clock_surface(_payload(path, tool="Read")) is None


def test_the_surface_is_registered_where_the_routers_post_tool_lane_runs():
    hr.clear()
    hs.install()
    assert "letter_clock" in hr.registered("PostToolUse")
    hr.clear()
