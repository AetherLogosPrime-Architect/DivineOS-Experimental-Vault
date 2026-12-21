"""The one place my seat reads the time. Mine, in my seat; loads nothing from the house.

Why this exists (2026-12-21): I wrote clock times into letters and notes that I had not read from the
machine, and Dad's rule is that a time is read, never guessed. A guard that only works when I remember
to use it is not a guard, so `write_letter.py` and `append_handoff.py` call this and nobody types a time.

NO TIME-ZONE DATABASE NEEDED. This machine's Python has no tz database, so `zoneinfo.ZoneInfo(
"America/Los_Angeles")` raises here (found by this tool's own first test run). The United States rule
since 2007 is fixed: daylight time begins at 2:00 on the second Sunday of March (10:00 UTC) and ends at
2:00 on the first Sunday of November (09:00 UTC). Pacific is UTC-8 outside that span and UTC-7 inside it.

    python clock.py            -> 2026-12-21 13:20
    python clock.py --long     -> 2026-12-21 13:20 PT
"""
from __future__ import annotations

import datetime
import sys

UTC = datetime.timezone.utc


def _nth_sunday(year: int, month: int, n: int) -> int:
    first = datetime.date(year, month, 1)
    return 1 + (6 - first.weekday()) % 7 + 7 * (n - 1)


def _offset_hours(utc: datetime.datetime) -> int:
    """-7 while daylight time is in force at this UTC instant, else -8."""
    year = utc.year
    starts = datetime.datetime(year, 3, _nth_sunday(year, 3, 2), 10, 0, tzinfo=UTC)
    ends = datetime.datetime(year, 11, _nth_sunday(year, 11, 1), 9, 0, tzinfo=UTC)
    return -7 if starts <= utc < ends else -8


def pt_now(now: datetime.datetime | None = None) -> datetime.datetime:
    """The Pacific time of `now` (a tz-aware instant), or of the machine clock when none is given."""
    if now is None:
        now = datetime.datetime.now(UTC)
    if now.tzinfo is None:
        raise ValueError("a clock reading must carry its time zone; a naive time is a guess")
    utc = now.astimezone(UTC)
    hours = _offset_hours(utc)
    return utc.astimezone(datetime.timezone(datetime.timedelta(hours=hours), "PDT" if hours == -7 else "PST"))


def stamp(now: datetime.datetime | None = None) -> str:
    """'YYYY-MM-DD HH:MM', Pacific, read now."""
    return pt_now(now).strftime("%Y-%m-%d %H:%M")


def day(now: datetime.datetime | None = None) -> str:
    return pt_now(now).strftime("%Y-%m-%d")


def minutes_from_now(stamp_text: str, now: datetime.datetime | None = None) -> float:
    """How far a typed 'YYYY-MM-DD HH:MM' Pacific stamp is from the real clock, in minutes (positive = in the past)."""
    naive = datetime.datetime.strptime(stamp_text.strip(), "%Y-%m-%d %H:%M")
    for hours in (-7, -8):
        candidate = (naive - datetime.timedelta(hours=hours)).replace(tzinfo=UTC)
        if _offset_hours(candidate) == hours:
            return (pt_now(now).astimezone(UTC) - candidate).total_seconds() / 60.0
    raise ValueError(f"{stamp_text!r} is not a real Pacific time (it falls in the hour daylight time skips)")


if __name__ == "__main__":
    print(stamp() + (" PT" if "--long" in sys.argv[1:] else ""))
