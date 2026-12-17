"""The time on a letter's Written line is checked against the machine clock (prereg-64010405f5ca, 2026-12-17).

2026-12-16 night: both seats typed a time onto the ``Written:`` line of letters to each other and labelled it "read from the
clock". Aether did it three times in a few hours (1:10 AM when the machine said 12:18; 12:40 when it said 12:33), Aria once.
"Read it, do not write it" is a resolution; a rule I must recall at the moment of writing is the thing that already failed.

This is the structure: after a letter is written, the one field is read and two times are compared. It judges nobody's words.
The machine's clock is the half the writer does not author (the same principle as ``_match_is_clock_sourced`` in the temporal
displacement detector, 2026-09-08). It informs and blocks nothing, and it says nothing when the stamp is honest.

``now`` is an argument everywhere so no test depends on the hour it runs (2026-09-12: a falsifier that went red by the clock).

WHAT IT DOES NOT SEE. A stamp that is wrong but inside ten minutes. A header with no time of day ("late evening"), which is
reported as could-not-read and never as ok. A time in the body of a letter. A letter written by any tool other than Write and
Edit. It tells the writer; it does not tell the other seat, so a letter never corrected still arrives with its stamp.

Built by Aether on his seat (134299a9f, 757c5233c) and carried here by hand on 2026-12-17, unchanged.
The pre-registration named in the first line is the one filed on his seat; on this seat the same mechanism is registered as
prereg-92c80ff1f766, so a reader looking it up here uses that one.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

SLACK_MINUTES = 10

_WRITTEN = re.compile(r"^\*\*Written:\*\*[ \t]*(?P<value>.+?)[ \t]*$", re.MULTILINE)
_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
# a clock reading with minutes: 12:33, 1:13 AM, 12:05 pm, 12:05 P.M.
_TIME = re.compile(r"\b(?P<h>[01]?\d|2[0-3]):(?P<m>[0-5]\d)\b(?:[ \t]*(?P<ap>[AaPp])\.?[Mm]\.?)?")
# an hour with no minutes: "about 1 AM"
_HOUR_ONLY = re.compile(r"\b(?P<h>1[0-2]|0?[1-9])[ \t]*(?P<ap>[AaPp])\.?[Mm]\.?\b")
_UTC = re.compile(r"\b(?:UTC|GMT|Z)\b")
_ZONE_REACH = 8  # characters after the time within which a zone word belongs to that time


def _read_stamp(value: str) -> tuple[int, int, bool, tuple[int, int, int] | None] | None:
    """(hour24, minute, names_utc, (y, m, d) or None) from the first time of day on the line, or None."""
    match = _TIME.search(value)
    if match is not None:
        hour, minute, ap = int(match.group("h")), int(match.group("m")), match.group("ap")
    else:
        match = _HOUR_ONLY.search(value)
        if match is None:
            return None
        hour, minute, ap = int(match.group("h")), 0, match.group("ap")
    if ap:
        if hour == 0 or hour > 12:
            return None
        hour = hour % 12 + (12 if ap.lower() == "p" else 0)
    date = _DATE.search(value)
    ymd = (int(date.group(1)), int(date.group(2)), int(date.group(3))) if date else None
    # The zone counts only when it sits right after the time itself (Aria's cold read, 2026-12-17): "1:07 AM Pacific
    # (09:07 UTC)" is a local stamp with a helpful UTC half, and reading it as UTC told the writer off for the half that
    # helps a reader on another clock.
    return hour, minute, bool(_UTC.search(value[match.end() : match.end() + _ZONE_REACH])), ymd


def _clock_text(hour: int, minute: int) -> str:
    return f"{hour % 12 or 12}:{minute:02d} {'AM' if hour < 12 else 'PM'}"


def _machine_reading(now: datetime, in_utc: bool) -> datetime:
    """The machine's time as a naive datetime in the zone the stamp names."""
    return now.astimezone(timezone.utc).replace(tzinfo=None) if in_utc else now.replace(tzinfo=None)


def stamp_state(text: str, now: datetime) -> str:
    """``no-written-line``, ``could-not-read``, ``ok`` or ``off``: four answers, never collapsed into silence."""
    line = _WRITTEN.search(text)
    if line is None:
        return "no-written-line"
    stamp = _read_stamp(line.group("value"))
    if stamp is None:
        return "could-not-read"
    hour, minute, in_utc, ymd = stamp
    ref = _machine_reading(now, in_utc)
    try:
        if ymd is not None:
            gap = abs(datetime(*ymd, hour, minute) - ref)
        else:
            # No date on the line: the stamp is on whichever of yesterday, today or tomorrow sits nearest the machine's
            # time, so an honest 11:58 PM checked at 12:03 AM is five minutes old and not twenty-three hours ahead.
            candidates = (
                datetime.combine(ref.date() + timedelta(days=d), datetime.min.time()).replace(
                    hour=hour, minute=minute
                )
                for d in (-1, 0, 1)
            )
            gap = min(abs(day - ref) for day in candidates)
    except ValueError:
        return "could-not-read"
    return "ok" if gap <= timedelta(minutes=SLACK_MINUTES) else "off"


def stamp_problem(text: str, now: datetime) -> str | None:
    """One plain line when the Written time is off by more than the slack, naming both times; otherwise None."""
    if stamp_state(text, now) != "off":
        return None
    line = _WRITTEN.search(text)
    hour, minute, in_utc, ymd = _read_stamp(line.group("value"))  # type: ignore[union-attr, misc]
    ref = _machine_reading(now, in_utc)
    said_day = f"{ymd[0]:04d}-{ymd[1]:02d}-{ymd[2]:02d}" if ymd else f"{ref:%Y-%m-%d}"
    zone = "UTC" if in_utc else "the machine's own zone"
    return (
        f"This letter's Written line says {said_day} {_clock_text(hour, minute)}; the machine clock says "
        f"{ref:%Y-%m-%d} {_clock_text(ref.hour, ref.minute)} ({zone}). "
        f"Change the Written line to the machine's time."
    )
