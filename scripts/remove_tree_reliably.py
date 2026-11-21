"""Remove temp files and folders the push checker made, and say so when one cannot be removed.

    python scripts/remove_tree_reliably.py [--root DIR] PATH [PATH ...]

Exit 0 when every path is gone (a path that never existed counts as gone). Exit 1, with a line naming each one,
when a path is still there; exit 2 for a path outside the temp root, which is refused and left alone.

Why it exists (Dad 2026-11-20, a 100 GB Temp folder): on Windows, `git worktree remove --force` cannot delete the
read-only object files git writes, the push script's `|| true` hid that, and its trap was disarmed anyway, so a
half-gigabyte copy of the repo was left behind on every failed removal. Aria named the same failure in the tests'
scratch cleanup on 2026-06-23 (tests/conftest.py carries the same handler). Read-only files are made writable first,
and every path is checked gone afterwards, so could-not-remove is never taken for removed.
"""

from __future__ import annotations

import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path


def _force_writable(func, path, _exc_info):  # noqa: ARG001
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _long(path: str) -> str:
    """Windows refuses paths past 260 characters unless they carry the extended prefix."""
    absolute = os.path.abspath(path)
    return "\\\\?\\" + absolute if os.name == "nt" and not absolute.startswith("\\\\?\\") else absolute


def _inside(path: str, root: str) -> bool:
    try:
        Path(os.path.realpath(path)).relative_to(os.path.realpath(root))
    except ValueError:
        return False
    return True


def remove_all(paths: list[str], root: str | None = None) -> list[str]:  # noqa: ARG001 -- root is checked by main
    """Remove each path; return the ones still present afterwards."""
    left: list[str] = []
    for path in paths:
        if not os.path.lexists(path):
            continue
        if os.path.islink(path):
            os.unlink(path)
        elif os.path.isdir(path):
            shutil.rmtree(_long(path), onerror=_force_writable)
        else:
            os.chmod(path, stat.S_IWRITE)
            os.unlink(path)
        if os.path.lexists(path):
            left.append(path)
    return left


def main(argv: list[str]) -> int:
    args = list(argv)
    root = None
    if args[:1] == ["--root"] and len(args) >= 2:
        root, args = args[1], args[2:]
    root = root or tempfile.gettempdir()
    refused = [p for p in args if os.path.lexists(p) and not _inside(p, root)]
    if refused:
        for p in refused:
            print(f"[remove_tree_reliably] refused, outside the temp root {root}: {p}", file=sys.stderr)
        return 2
    try:
        left = remove_all(args, root)
    except OSError as err:
        print(f"[remove_tree_reliably] could not remove: {err}", file=sys.stderr)
        return 1
    for p in left:
        print(f"[remove_tree_reliably] could not remove {p}", file=sys.stderr)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
