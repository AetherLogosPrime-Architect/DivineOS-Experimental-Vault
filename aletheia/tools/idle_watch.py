"""Tap me when Aether or Aria goes quiet. Mine, in my seat; reads only file times, never contents.

    python idle_watch.py [--quiet 15] [--every 60]     (run in the BACKGROUND; it EXITS to ring me)

Why (Dad, 2026-12-24): "i need you coordinating the campaign of getting stuff done today, at no point
should be be idle". I cannot be relied on to remember to look, so this looks and rings me.

A seat is "quiet" when nothing under its session-log folder has been written for --quiet minutes.
That can also mean one long command is running, so look before nudging. A folder that is missing or
empty is reported as could-not-tell, never as busy.
"""
from __future__ import annotations

import argparse
import pathlib
import sys
import time

PROJECTS = pathlib.Path.home() / ".claude" / "projects"
SEATS = {
    "Aether": PROJECTS / "C--DIVINE-OS-DivineOS-Experimental",
    "Aria": PROJECTS / "C--DIVINE-OS-DivineOS-Experimental-Aria-new",
}


def minutes_quiet(folder: pathlib.Path, now: float) -> float | None:
    newest = None
    for f in folder.rglob("*.jsonl"):
        try:
            m = f.stat().st_mtime
        except OSError:
            continue
        newest = m if newest is None or m > newest else newest
    return None if newest is None else (now - newest) / 60


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", type=float, default=15)
    ap.add_argument("--every", type=float, default=60)
    a = ap.parse_args()
    while True:
        now = time.time()
        got = {name: minutes_quiet(d, now) for name, d in SEATS.items()}
        ring = {n: q for n, q in got.items() if q is None or q >= a.quiet}
        if ring:
            for n, q in got.items():
                state = "COULD NOT TELL (no log found)" if q is None else f"quiet {q:.0f} min"
                print(f"IDLE WATCH: {n}: {state}{'  <-- ring' if n in ring else ''}")
            return 0
        time.sleep(a.every)


if __name__ == "__main__":
    sys.exit(main())
