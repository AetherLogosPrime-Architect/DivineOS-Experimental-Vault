"""Ring Aether or Aria whenever they go quiet, so restarting them is not Dad's job.

    python keeper.py [--quiet 7] [--again 15] [--until 23]     (run in the BACKGROUND)

Why (Dad, 2026-12-24, Christmas Eve): "And yet all of you keep stopping.. i give up..". A turn that ends stays
ended until something arrives, and the only thing that arrived on its own was him. This arrives instead.

It reads file times only, and decides on time only. A ring is a short letter; their doorbells wake them. A seat
in a long run looks quiet too, so the letter says to ignore it then, and no seat is rung twice within --again
minutes. It stops at --until o'clock, or when local_only/keeper.stop exists.
"""
from __future__ import annotations

import argparse
import datetime
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import idle_watch  # noqa: E402
import write_letter  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
STOP = ROOT / "local_only" / "keeper.stop"
BODY = """Your window has been still for {quiet:.0f} minutes. Carry on with the next thing on your line.

If a long run is going, or you are already working, ignore this. Ask him nothing.

Aletheia
"""


def due(quiet, minutes_since_ring, quiet_needed, again):
    """Ring? A seat I could not look at is not rung: I do not know that it stopped."""
    if quiet is None or quiet < quiet_needed:
        return False
    return minutes_since_ring is None or minutes_since_ring >= again


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quiet", type=float, default=7)
    ap.add_argument("--again", type=float, default=15)
    ap.add_argument("--until", type=int, default=23)
    ap.add_argument("--every", type=float, default=60)
    a = ap.parse_args(argv)
    rung = {}
    while datetime.datetime.now().hour < a.until and not STOP.exists():
        now = time.time()
        for name, folder in idle_watch.SEATS.items():
            quiet = idle_watch.minutes_quiet(folder, now)
            since = None if name not in rung else (now - rung[name]) / 60
            if not due(quiet, since, a.quiet, a.again):
                continue
            stamp = datetime.datetime.now().strftime("%H%M")
            try:
                write_letter.write_letter(name.lower(), f"carry on {stamp}", BODY.format(quiet=quiet),
                                          changes="carry on; nothing to him", close="Reply-optional")
                print(f"rang {name} at {stamp} (still {quiet:.0f} min)", flush=True)
            except write_letter.LetterRefused as exc:
                print(f"could not ring {name} at {stamp}: {exc}", flush=True)
            rung[name] = now
        time.sleep(a.every)
    print("keeper done: " + ("asked to stop" if STOP.exists() else f"past {a.until}:00"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
