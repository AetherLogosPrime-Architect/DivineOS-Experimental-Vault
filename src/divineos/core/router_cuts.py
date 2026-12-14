"""Count what the router cut, with a denominator, from the tail of the seat's own fire log.

The router writes a ``withheld`` row for each surface its FINAL packing cut (``hook_router.main``, 2026-12-14), and
nothing read those rows: written, not built. This is the reader, the smallest slice of the walked 2026-11-12 pulse-reader
draft (docs/drafts/a_pulse_reader_for_the_router_log_draft_2026-11-12.md). It is plugged in by one always-present row in
the briefing dashboard, so it arrives on its own. Walk walk-954744bb776b.

What it says, and only that: the router cut N of M of its own dispatches. It does not say a line failed to reach me
(that is the arrival control's claim, a different witness), and zero is not safety: a shell hook's text or the table
hook's drawer filing is outside what the router packs.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field
from pathlib import Path

#: How far back a count reaches, and how much of the file's end is read for it (the log is tens of megabytes).
WINDOW_SECONDS = 86_400
TAIL_BYTES = 8 * 1024 * 1024

#: The floor of the window, and it is two facts in one number (walk-954744bb776b, Holmes; the falsifier of 2026-12-14).
#: (1) The cut writer began at 1797282709.0 (the commit that added it): a dispatch before that could not have shown a
#: cut even if one happened, so counting it would call it clean. (2) The two seats stopped sharing this log file at
#: 1797283451.214, Aria's last row in the shared file (read from the file itself; her home file and this one were each
#: read by both seats afterwards, zero rows of the other's in either). The later of the two is the floor, so no
#: dispatch of the other seat can be inside the window and the count says nothing about another seat. It stops
#: mattering a day on.
WRITER_SINCE = 1797283451.215

CUT_STATE = "withheld"
DRILL_DOWN = "python -m divineos.core.router_cuts"


@dataclass(frozen=True)
class CutCount:
    """Three states that never collapse: read and found (``read``), read and the window held nothing (``empty``),
    and could not read (``could-not-read``). ``per_event`` maps an event to (cuts, dispatches)."""

    state: str
    detail: str = ""
    first_t: float | None = None
    last_t: float | None = None
    bad_lines: int = 0
    per_event: dict[str, tuple[int, int]] = field(default_factory=dict)
    cut_surfaces: dict[tuple[str, str], int] = field(default_factory=dict)

    @property
    def cuts(self) -> int:
        return sum(c for c, _ in self.per_event.values())

    @property
    def dispatches(self) -> int:
        return sum(d for _, d in self.per_event.values())


def count_cuts(path: Path | None = None, now: float | None = None) -> CutCount:
    """Read the tail of the log and count cuts against dispatches, per event.

    A dispatch is a distinct row time among rows that are NOT cut rows: ``dispatch()`` writes every surface row of one
    dispatch with one timestamp, while the cut rows are written a few milliseconds later from ``main()``, so counting
    their times would turn each cut into a phantom extra dispatch (Polya).
    """
    if path is None:
        from divineos.core.hook_router import fires_log_path

        path = fires_log_path()
    now = time.time() if now is None else now
    try:
        size = path.stat().st_size
        start_at = max(0, size - TAIL_BYTES)
        with path.open("rb") as fh:
            fh.seek(start_at)
            data = fh.read()
    except OSError as exc:
        return CutCount(state="could-not-read", detail=f"{path.name}: {type(exc).__name__}")
    lines = data.split(b"\n")
    if start_at > 0:
        lines = lines[1:]  # the first line of a mid-file read is a fragment
    window_start = max(now - WINDOW_SECONDS, WRITER_SINCE)
    times: dict[str, set[float]] = {}
    cuts: dict[tuple[str, str], int] = {}
    seen: list[float] = []
    bad = 0
    for raw in lines:
        if not raw.strip():
            continue
        try:
            row = json.loads(raw.decode("utf-8", errors="replace"))
            t = float(row["t"])
            event = str(row["event"])
            surface = str(row["surface"])
            state = str(row["state"])
        except (ValueError, KeyError, TypeError):
            bad += 1
            continue
        if t < window_start:
            continue
        seen.append(t)
        if state == CUT_STATE:
            cuts[(event, surface)] = cuts.get((event, surface), 0) + 1
        else:
            times.setdefault(event, set()).add(t)
    if not seen:
        return CutCount(state="empty", detail="no rows in the window", bad_lines=bad)
    per_event: dict[str, tuple[int, int]] = {}
    for event in sorted(set(times) | {e for e, _ in cuts}):
        n_cut = sum(n for (e, _), n in cuts.items() if e == event)
        per_event[event] = (n_cut, len(times.get(event, ())))
    return CutCount(
        state="read",
        first_t=min(seen),
        last_t=max(seen),
        bad_lines=bad,
        per_event=per_event,
        cut_surfaces=cuts,
    )


def _clock(t: float | None) -> str:
    return "?" if t is None else time.strftime("%H:%M", time.localtime(t))


def describe(c: CutCount) -> str:
    """One plain line. It says what the router did and what it cannot see, and names the second witness."""
    if c.state == "could-not-read":
        return f"could not read the router log ({c.detail}); a missing count is not a zero"
    if c.state == "empty":
        return "no router dispatches in the window (the log was read; there was nothing to count)"
    by_event = ", ".join(f"{e} {n}/{d}" for e, (n, d) in c.per_event.items())
    return (
        f"{c.cuts} cut of {c.dispatches} dispatches, router-packed surfaces only "
        f"(log read {_clock(c.first_t)}-{_clock(c.last_t)}). By event: {by_event}. "
        f"Cross-check with: divineos arrival-control status"
    )


def main() -> int:
    """Print the count and, under it, each surface that was cut and how often. The briefing row points here."""
    c = count_cuts()
    print(describe(c))
    for (event, surface), n in sorted(c.cut_surfaces.items()):
        print(f"  {event}: {surface} x{n}")
    print(
        "  (A checkout with no marker, such as a clean copy under C:/w-*, falls back to the shared log, so its "
        "dispatches are not this seat's and can fall outside this count.)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
