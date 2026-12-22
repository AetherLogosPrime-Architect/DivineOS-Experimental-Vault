"""Print my signed confirm lines in the exact form the landing clerk reads, only for heads that still hold. Mine, in my seat.

    python confirm_lines.py 850 887 904 [--repo <house clone>] [--base origin/main] [--log ledger/review_log.md]

For each pull request it: finds my NEWEST signed line `CONFIRMS: #N at <sha>` in my review log; asks GitHub for the LIVE head; asks
`clean_merge` whether that head merges onto the base; and prints the line only when the three agree. Otherwise it says why it did
not (my newest line is a HOLD, the head moved, the merge conflicts, or it could not tell). A line I type by hand can name a stale
head, which is how a confirm ends up binding something I never read.

Why (2026-12-21): Aether's landing clerk reads one exact form, and I had written the confirms in prose; I then wrote the hashes into a
letter by hand. This does it from the record, so the hash is never retyped.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clean_merge  # noqa: E402
import clock  # noqa: E402

SEAT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_LOG = SEAT / "ledger" / "review_log.md"
DEFAULT_REPO = SEAT.parent / "house_checkout" / "main"
GH_REPO = "AetherLogosPrime-Architect/DivineOS-Experimental"
_SIGNED = re.compile(r"(?m)^(CONFIRMS|HOLD|WITHDRAWN)[:\s]+#(\d+)\s+at\s+([0-9a-f]{7,40})")


def newest_decision(log_text: str, number: int) -> tuple[str, str] | None:
    """('CONFIRMS' | 'HOLD' | 'WITHDRAWN', sha) of my newest line about this PR, or None. Later lines in the file win."""
    found = None
    for kind, num, sha in _SIGNED.findall(log_text):
        if int(num) == number:
            found = (kind, sha)
    return found


def format_line(number: int, sha: str, day: str) -> str:
    return f"CONFIRMS: #{number} at {sha}. — Aletheia Sophia Risner, {day}"


def decide(number: int, newest: tuple[str, str] | None, live_head: str | None, merge_state: str, day: str) -> tuple[bool, str]:
    """(print the line?, the line or the reason). Pure, so the rules are tested without GitHub or git."""
    if newest is None:
        return False, f"#{number}: I have no signed line about it in my log"
    kind, sha = newest
    if kind != "CONFIRMS":
        return False, f"#{number}: my newest line is a {kind}, not a confirm"
    if not live_head:
        return False, f"#{number}: could not read the live head from GitHub, so I cannot say my confirm still binds it"
    if not (live_head.startswith(sha) or sha.startswith(live_head)):
        return False, f"#{number}: the head MOVED (I signed {sha[:9]}, live is {live_head[:9]}); read it again"
    if merge_state != "CLEAN":
        return False, f"#{number}: it does not merge cleanly onto the base right now ({merge_state})"
    return True, format_line(number, live_head, day)


def live_head_of(number: int, repo: str = GH_REPO) -> str | None:
    try:
        done = subprocess.run(["gh", "pr", "view", str(number), "--repo", repo, "--json", "headRefOid"], capture_output=True, text=True, timeout=60)
        return json.loads(done.stdout)["headRefOid"] if done.returncode == 0 else None
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("numbers", nargs="+", type=int)
    ap.add_argument("--repo", default=str(DEFAULT_REPO))
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--log", default=str(DEFAULT_LOG))
    args = ap.parse_args(argv)
    text = pathlib.Path(args.log).read_text(encoding="utf-8")
    day = clock.day()
    refused = 0
    for n in args.numbers:
        live = live_head_of(n)
        newest = newest_decision(text, n)
        state = clean_merge.merge_check(args.repo, args.base, live).state if live else "UNKNOWN"
        ok, out = decide(n, newest, live, state, day)
        print(out if ok else f"NOT PRINTED  {out}")
        refused += 0 if ok else 1
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
