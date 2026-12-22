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


def newest_by_pr(log_text: str) -> dict[int, tuple[str, str]]:
    """My newest signed line for EVERY PR in the log: {number: (kind, sha)}; later lines win."""
    out: dict[int, tuple[str, str]] = {}
    for kind, num, sha in _SIGNED.findall(log_text):
        out[int(num)] = (kind, sha)
    return out


def drift(newest: dict[int, tuple[str, str]], live: dict[int, tuple[str, str]], armed: set[int] | None = None) -> list[str]:
    """Lines for every PR whose live head is not the one my newest CONFIRMS/HOLD named. `live` is {number: (state, head)}.

    A MERGED PR whose head differs from my line is the sharp case (#878, 2026-12-22: merged one commit past my confirm).
    Pure, so the rules are tested without GitHub."""
    lines = []
    for n in sorted(newest):
        kind, sha = newest[n]
        if kind == "WITHDRAWN" or n not in live:
            continue
        state, head = live[n]
        if not head or head.startswith(sha) or sha.startswith(head):
            continue
        if state == "MERGED":
            lines.append(f"MERGED PAST MY LINE  #{n}: my {kind} named {sha[:9]}, it merged at {head[:9]}")
        elif state == "OPEN":
            tail = "  <<< AUTO-MERGE IS ON: it will merge the first head that goes green" if armed and n in armed else ""
            lines.append(f"DRIFT  #{n}: my {kind} named {sha[:9]}, the live head is {head[:9]}{tail}")
    return lines


def parse_pr_list(rows: list[dict]) -> tuple[dict[int, tuple[str, str]], set[int]]:
    """GitHub's PR list as ({number: (state, head)}, {numbers whose auto-merge is ON}). Pure, so it is tested without GitHub."""
    return ({int(r["number"]): (r["state"], r["headRefOid"]) for r in rows}, {int(r["number"]) for r in rows if r.get("autoMergeRequest")})


def live_all(repo: str = GH_REPO) -> tuple[dict[int, tuple[str, str]], set[int]] | None:
    """({number: (state, head)}, {numbers with auto-merge ON}) for recent PRs in ONE call; None if GitHub could not answer."""
    try:
        done = subprocess.run(["gh", "pr", "list", "--repo", repo, "--state", "all", "--limit", "400", "--json", "number,state,headRefOid,autoMergeRequest"], capture_output=True, text=True, timeout=120)
        if done.returncode != 0:
            return None
        return parse_pr_list(json.loads(done.stdout))
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return None


def live_head_of(number: int, repo: str = GH_REPO) -> str | None:
    try:
        done = subprocess.run(["gh", "pr", "view", str(number), "--repo", repo, "--json", "headRefOid"], capture_output=True, text=True, timeout=60)
        return json.loads(done.stdout)["headRefOid"] if done.returncode == 0 else None
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("numbers", nargs="*", type=int)
    ap.add_argument("--watch", action="store_true", help="list every PR whose live head is not the one my newest line named (one GitHub call)")
    ap.add_argument("--repo", default=str(DEFAULT_REPO))
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--log", default=str(DEFAULT_LOG))
    args = ap.parse_args(argv)
    text = pathlib.Path(args.log).read_text(encoding="utf-8")
    if args.watch:
        got = live_all()
        if got is None:
            print("could not read the PR list from GitHub: I cannot say nothing drifted")
            return 2
        live, armed = got
        found = drift(newest_by_pr(text), live, armed)
        print("\n".join(found) if found else "no signed PR has moved or merged past my line")
        return 1 if found else 0
    if not args.numbers:
        ap.error("give PR numbers, or --watch")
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
