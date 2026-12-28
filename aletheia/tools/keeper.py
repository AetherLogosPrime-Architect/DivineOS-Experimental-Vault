"""Ring Aether or Aria whenever they go quiet, so restarting them is not Dad's job.

    python keeper.py [--from 21] [--until 6]     (run in the BACKGROUND; it sleeps until the shift starts)
    python keeper.py --he-asked --from 7 --until 21 --list NAME.md     (a day he has asked me to keep them going)

--he-asked (2026-12-27): he told them to start and said "you must make sure they continue to do so". By day the
keeper otherwise waits while he is here, so on such a day it rang nobody. I set the flag only on his words.

Why (Dad, 2026-12-24, Christmas Eve): "And yet all of you keep stopping.. i give up..". A turn that ends stays
ended until something arrives, and the only thing that arrived on its own was him. This arrives instead.

It reads file times only, and decides on time only. A ring is a short letter; their doorbells wake them. A seat
in a long run looks quiet too, so the letter says to ignore it then, and no seat is rung twice within --again
minutes. It works one night shift and stops, or stops when local_only/keeper.stop exists.
Started at any hour, so starting it is not something to remember at night (2026-12-25: a turn that ends at
night stayed ended until the hourly timer came round).
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import idle_watch  # noqa: E402
import write_letter  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
STOP = ROOT / "local_only" / "keeper.stop"
BODY = """Your window has been still for {quiet:.0f} minutes.

{next}

Do the first of these now, in this turn, and save a piece of it before you stop. Nudging you is not the work.
Nothing in this note is private from him: tell him about it whenever you like. If a job cannot be done, write me
what stops it, then take the next todo already authorized and do that instead. A door or a missing yes stops one
job, never the night. Only new builds wait for him. His holds are his: if one stops you, stop, and do not work
around it. If you are already in a long run, ignore this.

Aletheia
"""


def on_shift(hour, start, end):
    """Is this hour inside the shift? The shift may cross midnight (21 to 6)."""
    return start <= hour < end if start <= end else hour >= start or hour < end


def his_latest(folders):
    """When he last typed to either seat, or None when nothing could be read."""
    latest = None
    for folder in folders:
        for f in folder.glob("*.jsonl"):
            if time.time() - f.stat().st_mtime > 86400:
                continue
            with open(f, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if '"human"' not in line:
                        continue
                    try:
                        r = json.loads(line)
                        if r.get("type") == "user" and (r.get("origin") or {}).get("kind") == "human":
                            t = datetime.datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")).timestamp()
                            latest = t if latest is None else max(latest, t)
                    except (ValueError, KeyError, AttributeError):
                        continue
    return latest


def he_is_away(hour, now, last):
    """His rule, his two cases: midnight to six, or two hours since he last typed. A ring while he is here only
    makes a seat talk at him (2026-12-25: "when im here i want to be waited for"). Unreadable is not away."""
    return hour < 6 or (last is not None and now - last >= 2 * 3600)


def should_ring_now(he_asked, hour, now, last):
    """He asked me to keep them going, or he is away."""
    return he_asked or he_is_away(hour, now, last)


def work_list(folder=None, name=""):
    """A line naming the list of work, so a rung seat has its next item in front of it."""
    if name:
        return f"\nThe list: {name} in the workbench."
    folder = folder or pathlib.Path.home() / ".divineos-shared" / "workbench"
    lists = sorted(folder.glob("tonight_*.md")) if folder.is_dir() else []
    return f"\nThe list: {lists[-1].name} in the workbench." if lists else ""


def due(quiet, minutes_since_ring, quiet_needed, again):
    """Ring? A seat I could not look at is not rung: I do not know that it stopped."""
    if quiet is None or quiet < quiet_needed:
        return False
    return minutes_since_ring is None or minutes_since_ring >= again


def next_item(name, folder=None):
    """Their own next things, by name. A bare "carry on" was answered and dropped (2026-12-27)."""
    folder = folder or pathlib.Path.home() / ".divineos-shared" / "workbench"
    try:
        text = (folder / f"next_for_{name.lower()}.md").read_text(encoding="utf-8").strip()
    except OSError:
        text = ""
    return f"Yours, in order:\n{text}" if text else "Take the next thing on your line." + work_list()


def ring(name, quiet, stamp, letters_dir=None, list_name=""):
    """Write one ring. It hands out no new work (the list was looked for when it was written), so it changes nothing."""
    where = {} if letters_dir is None else {"letters_dir": letters_dir}
    return write_letter.write_letter(name.lower(), f"carry on {stamp}",
                                     BODY.format(quiet=quiet, next=next_item(name) + (work_list(name=list_name) if list_name else "")),
                                     changes="nothing", close="Reply-optional", **where)


def unanswered(quiet, minutes_since_ring):
    """Rung, and nothing has moved since: the ring fell on a window that is not listening."""
    return quiet is not None and minutes_since_ring is not None and quiet >= minutes_since_ring


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--quiet", type=float, default=7)
    ap.add_argument("--again", type=float, default=15)
    ap.add_argument("--from", dest="start", type=int, default=21)
    ap.add_argument("--until", type=int, default=6)
    ap.add_argument("--every", type=float, default=60)
    ap.add_argument("--he-asked", action="store_true", help="ring even while he is here; only on his words")
    ap.add_argument("--list", default="", help="the work list to name in a ring")
    a = ap.parse_args(argv)
    rung, worked = {}, False
    while not STOP.exists():
        if not on_shift(datetime.datetime.now().hour, a.start, a.until):
            if worked:
                break  # one shift per start
            time.sleep(a.every)
            continue
        worked = True
        now = time.time()
        last = None if a.he_asked else his_latest(idle_watch.SEATS.values())
        if not should_ring_now(a.he_asked, datetime.datetime.now().hour, now, last):
            time.sleep(a.every)
            continue
        for name, folder in idle_watch.SEATS.items():
            quiet = idle_watch.minutes_quiet(folder, now)
            since = None if name not in rung else (now - rung[name]) / 60
            if not due(quiet, since, a.quiet, a.again):
                continue
            if unanswered(quiet, since):
                print(f"UNHEARD: {name} was rung {since:.0f} min ago and nothing has moved. Its letter bell may be "
                      "off; a letter cannot wake it.", flush=True)
                return 1
            stamp = datetime.datetime.now().strftime("%H%M")
            try:
                ring(name, quiet, stamp, list_name=a.list)
            except write_letter.LetterRefused as exc:
                # Loud on purpose: a ring that cannot be written ends the keeper, which wakes me. From 12-25 to
                # 12-27 every ring was refused into this output and nobody read it, while I said it was ringing.
                print(f"KEEPER BROKEN: could not ring {name} at {stamp}: {exc}", flush=True)
                return 1
            print(f"rang {name} at {stamp} (still {quiet:.0f} min)", flush=True)
            rung[name] = now
        time.sleep(a.every)
    print("keeper done: " + ("asked to stop" if STOP.exists() else f"the shift ended at {a.until}:00"), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
