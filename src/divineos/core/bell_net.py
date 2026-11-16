"""When the bell's safety net may retire itself, decided from the re-arm log and nothing else.

The alive-guard Stop hook holds a reply while no bell listens, as a net under the automatic re-arm.
Its role line says the net stops holding once the re-arm has proved itself. A bar written only in a
comment rots (Breaker, walk-9e1ace756cff), so this is the part that runs it. The hook asks
`net_may_retire_from_file` and the answer comes from `bell_rearm_log.txt`, whose lines are
`<UTC timestamp> <seat> <message>`, appended in the order things happened.

THE BAR IS COUNTED IN EVENTS, NEVER DAYS (Dad 2026-10-21: "never use time or days as a trial method, we
use events or uses"). The first version of this file said seven days; his own rule, surfaced by the
correction store on 2026-11-16, said otherwise, and the rewrite also removed the clock and the
time-zone arithmetic. The bar: BAR_STARTS automatic START lines for the seat since that seat's last
FALLBACK line, in log order.

The dangerous answer is the explicit one: True means the net may stop holding, and it is True only when
proven. Anything unreadable, malformed, short of history or ambiguous is False, so the net keeps holding.

Only a START line counts. A skipped pass says a bell was already up, which a bell kept up by hand makes
true every time and so proves nothing about whether the automatic path works. The seat is matched as a
whole field, never as a substring, because the one log carries both seats and a message can name the
other. The hook still writes a fallback line when a retired net would have held, so a missed bell resets
this count by itself.

Pre-registered: prereg-c89302ef0559 (written when the bar was days; the count of events replaces it, see
the draft). It does not detect a log edited by hand; a hash chain over the log is a named later slice.
"""

from __future__ import annotations

from pathlib import Path

#: Automatic starts since a seat's last fallback that retire the net. Measured 2026-11-16 on the real
#: log: aria had 50 since its last fallback, aether 204 with none; 100 is a bar aria has not met yet.
BAR_STARTS = 100

_START = "start:"
_FALLBACK = "fallback:"
_STAMP_LENGTH = len("2026-11-16T09:00:00Z")


def _seat_and_message(line: str) -> tuple[str, str] | None:
    """(seat, message) for a well-formed line, else None. A malformed line is skipped, never guessed.

    The stamp is checked only for its shape and never used: the order of the lines is the order of events."""
    parts = line.strip().split(" ", 2)
    if len(parts) != 3:
        return None  # both-empty: a short line and a badly shaped stamp both mean "not a log line", skipped alike
    stamp, seat, message = parts
    if (
        len(stamp) != _STAMP_LENGTH
        or stamp[10] != "T"
        or not stamp.endswith("Z")
        or not stamp[:4].isdigit()
    ):
        return None  # both-empty: a short line and a badly shaped stamp both mean "not a log line", skipped alike
    return seat, message


def net_may_retire(log_text: str, seat: str) -> bool:
    """True only when the bar is proven for this seat; every doubt is False."""
    starts_since_fallback = 0
    for raw in log_text.splitlines():
        row = _seat_and_message(raw)
        if row is None or row[0] != seat:
            continue
        message = row[1]
        if message.startswith(_FALLBACK):
            starts_since_fallback = 0
        elif message.startswith(_START):
            starts_since_fallback += 1
    return starts_since_fallback >= BAR_STARTS


def net_may_retire_from_file(log_path: Path, seat: str) -> bool:
    """The same answer from the log file; a file that cannot be read keeps the net."""
    try:
        text = log_path.read_text(encoding="utf-8")
    except OSError:
        return False
    return net_may_retire(text, seat)
