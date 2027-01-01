#!/usr/bin/env python
"""Open my own drawer: what have I put off that is finished, or has sat too long?

Dad, 2027-01-01: "they get a 'owed' stamp and put into a drawer.. never fixed.. and then more notes stacked on top".
A "- [w]" line in ledger/owed.md was where things went to be forgotten: the Stop guard holds only "- [ ]". This reads
every waiting line, asks GitHub about the requests it names, and remembers when I first saw it waiting.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import pathlib
import re
import subprocess
import sys

SEAT = pathlib.Path(__file__).resolve().parent.parent
OWED = SEAT / "ledger" / "owed.md"
SEEN = SEAT / "ledger" / "drawer_seen.json"
STALE_DAYS = 3
_NUMBER = re.compile(r"(?<![\w.-])#?([7-9]\d\d|1\d{3})(?![\d:-])")


def waiting(text):
    return [line[6:].strip() for line in text.splitlines() if line.startswith("- [w] ")]


def key(item):
    return hashlib.sha256(item.split(" | ")[0].encode("utf-8")).hexdigest()[:12]


def written_on(item, today):
    """The oldest date the line itself carries (MM-DD), so an old item is not counted as new on first sight."""
    days = []
    for month, day in re.findall(r"(?<![\d:-])(0[1-9]|1[0-2])-([0-3]\d)(?![\d:-])", item):
        try:
            d = datetime.date(today.year, int(month), int(day))
        except ValueError:
            continue
        days.append(d if d <= today else d.replace(year=today.year - 1))
    return min(days, default=today)


def flags(items, states, seen, today, stale=STALE_DAYS):
    """[(why, item)]: finished first, then the oldest. Records first sightings into `seen`."""
    done, old = [], []
    for item in items:
        first = datetime.date.fromisoformat(seen.setdefault(key(item), written_on(item, today).isoformat()))
        numbers = [int(n) for n in _NUMBER.findall(item.split(" | ")[0]) if int(n) < 1900]
        if numbers and all(states.get(n) in ("MERGED", "CLOSED") for n in numbers):
            done.append(("everything it names is finished: close it or say what is left", item))
        elif (today - first).days >= stale:
            old.append(((today - first).days, item))
    return done + [(f"waiting {days} days: chase it, do it myself, or drop it and say so", i) for days, i in sorted(old, reverse=True)]


def github_states():
    raw = subprocess.run(["gh", "pr", "list", "--repo", "AetherLogosPrime-Architect/DivineOS-Experimental", "--state", "all",
                          "--limit", "400", "--json", "number,state"], capture_output=True, text=True, encoding="utf-8",
                         timeout=60, check=True).stdout
    return {row["number"]: row["state"] for row in json.loads(raw)}


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    items = waiting(OWED.read_text(encoding="utf-8"))
    try:
        states = github_states()
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        print(f"COULD NOT ask GitHub ({type(exc).__name__}); finished ones are not marked below.")
        states = {}
    seen = json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else {}
    found = flags(items, states, seen, datetime.date.today())
    SEEN.write_text(json.dumps(seen, indent=1) + "\n", encoding="utf-8")
    print(f"{len(items)} waiting; {len(found)} need me:")
    for why, item in found:
        print(f"- {why}\n    {item[:170]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
