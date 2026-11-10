"""Carry a branch's change for named files into the live house, all or nothing.

Dad, 2026-11-05: "this is a bad habit that needs fixed everywhere, you need to stop avoiding the squeaky
floorboards", so the repairs on side branches are carried into the house I use. Two slips doing that by hand
the same morning: (1) copying a test file over the live one, losing an uncommitted edit that was in it;
(2) applying a two-part change as two separate edits, the first refused, leaving a hook calling helpers that
did not exist yet. Both come from doing it by hand, step by step.

This does it as one patch: it refuses if any named file has uncommitted changes in the live tree (naming it),
checks the whole patch first, and applies it atomically (git applies every hunk or none). It does not run
tests; it prints the command that does.

Usage: python scripts/carry_live.py <work-copy-dir> <path> [<path> ...]
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

LIVE = Path(__file__).resolve().parents[1]


def _git(repo: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", "-C", str(repo), *args], input=stdin, capture_output=True, text=True, check=False
    )


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    work, paths = Path(argv[1]), argv[2:]
    dirty = _git(LIVE, "status", "--porcelain", "--", *paths).stdout.strip()
    if dirty:
        print(
            "REFUSED: these files already have uncommitted changes in the live house, and carrying"
        )
        print("over them would lose those edits. Commit or carry them by hand first:")
        print(dirty)
        return 1
    patch = _git(work, "diff", "origin/main", "HEAD", "--", *paths).stdout
    if not patch.strip():
        print("NOTHING TO CARRY: the work copy has no difference from origin/main for those paths.")
        return 1
    checked = _git(LIVE, "apply", "--check", "-", stdin=patch)
    if checked.returncode != 0:
        print(
            "REFUSED: the patch does not apply cleanly to the live house, so nothing was changed:"
        )
        print(checked.stderr.strip())
        return 1
    applied = _git(LIVE, "apply", "-", stdin=patch)
    if applied.returncode != 0:
        print("FAILED after a clean check; read git's message, the tree may need a look:")
        print(applied.stderr.strip())
        return 1
    print(
        f"CARRIED {len(paths)} path(s) whole into the live house. Now run their tests there, for example:"
    )
    print("  python -m pytest <the tests for these files> -q -p no:cacheprovider")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
