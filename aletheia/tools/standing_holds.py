#!/usr/bin/env python
"""Which of my holds are still standing on an open job, and for how long.

2026-12-31: eight holds of mine had sat for a week or more. I had said each once, in a letter, and nothing ever brought it
back, so a refusal of mine quietly became a quarter of Dad's pile. The night's write slot runs this, and anything older
than three days goes to its builder again.

    python standing_holds.py
"""
import datetime
import pathlib
import re
import subprocess
import sys

import clock

SEAT = pathlib.Path(__file__).resolve().parent.parent
REPO = "AetherLogosPrime-Architect/DivineOS-Experimental"
OLD_DAYS = 3
VERDICT = re.compile(r"^(CONFIRMS|HOLD|WITHDRAWN): #(\d+) at ([0-9a-f]{7,40})")
DAY = re.compile(r"20\d\d-\d\d-\d\d")
SIGNED_ON = re.compile(r"Risner, (20\d\d-\d\d-\d\d)\s*$")


def last_verdicts(log: str) -> dict:
    """number -> (kind, sha, date). The newest verdict wins. The date is the line's own, else the newest heading above it;
    a repeat of the same verdict on the same head keeps the earlier date, so re-logging does not make a hold look young."""
    out, heading = {}, ""
    for line in log.splitlines():
        if line.startswith("## ") and (d := DAY.search(line)):
            heading = d.group(0)
        if not (m := VERDICT.match(line)):
            continue
        kind, n, sha = m.group(1), int(m.group(2)), m.group(3)
        own = SIGNED_ON.search(line)   # only the date I signed with: a branch name carries dates too
        date = own.group(1) if own else heading
        old = out.get(n)
        if old and old[0] == kind and old[1][:9] == sha[:9] and old[2]:
            date = old[2]
        out[n] = (kind, sha, date)
    return out


def standing(log: str, open_numbers, today: datetime.date):
    """[(number, days or None)] for open jobs whose newest verdict of mine is a HOLD, oldest first."""
    out = []
    for n, (kind, _sha, date) in last_verdicts(log).items():
        if kind == "HOLD" and n in open_numbers:
            days = (today - datetime.date.fromisoformat(date)).days if date else None
            out.append((n, days))
    return sorted(out, key=lambda r: -(r[1] if r[1] is not None else 999))


def main():
    try:
        raw = subprocess.run(["gh", "pr", "list", "--repo", REPO, "--state", "open", "--limit", "200", "--json", "number",
                              "-q", ".[].number"], capture_output=True, text=True, check=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"COULD NOT LOOK: the open list could not be read ({type(exc).__name__})", file=sys.stderr)
        return 3
    log = (SEAT / "ledger" / "review_log.md").read_text(encoding="utf-8")
    rows = standing(log, {int(x) for x in raw.split()}, datetime.date.fromisoformat(clock.stamp()[:10]))
    due = [r for r in rows if r[1] is None or r[1] >= OLD_DAYS]
    print(f"{len(rows)} holds standing, {len(due)} of them {OLD_DAYS} days or older: send these to their builders again")
    for n, days in due:
        print(f"  #{n}: {'age not recorded' if days is None else f'{days} days'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
