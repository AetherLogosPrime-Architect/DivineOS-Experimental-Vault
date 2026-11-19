"""Where each seat's checkout is, written down for the things that run without one.

A scheduled task has no working folder and cannot tell which seat's checkout to use; one shared
launcher serves both seats and each seat's checkout lives at a different path. So each seat writes
the path of its own checkout into a small pointer file in the shared folder, and the launcher reads
it (``scripts/night_timer_launcher.py``). Written 2026-11-19 after the night timer ran an
eight-day-old copy of its script. Walk walk-48693228a3a8.

THE POINTER IS WRITTEN ONLY FROM A SEALED CHECKOUT (one that carries the ``.envrc`` marker the
``divineos`` wrapper already requires). Aria, 2026-11-19: a scratch worktree that loads a briefing
would otherwise overwrite her seat's pointer and send the timer to a folder that is deleted next
week; refusing to write from an unsealed tree removes that case instead of detecting it. The pointer
lives in the shared folder, not a per-seat home, because there are two homes for one seat (a real
one and an empty twin) and it would be written into the wrong one.

Every outcome is a named string, so a caller can say what happened and "could not" never looks like
"did": ``written``, ``not-sealed``, ``seat-unknown``.
"""

from __future__ import annotations

import os
from pathlib import Path


def shared_dir() -> Path:
    """The shared folder both seats can see."""
    return Path.home() / ".divineos-shared"


def pointer_path(seat: str, shared: Path | None = None) -> Path:
    """Where the pointer for ``seat`` lives."""
    return (shared if shared is not None else shared_dir()) / "seats" / f"{seat}.checkout"


def write_checkout_pointer(
    repo_root: Path, shared: Path | None = None, seat: str | None = None
) -> str:
    """Record ``repo_root`` as this seat's checkout, if it is a sealed checkout.

    ``seat`` is resolved from the checkout's own data home when not given, and when it cannot be
    told nothing is written (a guessed seat would point the wrong seat's timer at this tree).
    """
    if seat is None:
        from divineos.core.sibling_audit_rounds import this_seat

        seat = this_seat() or ""
    if not seat:
        return "seat-unknown"
    if not (Path(repo_root) / ".envrc").is_file():
        return "not-sealed"
    target = pointer_path(seat, shared)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".checkout.tmp")
    tmp.write_text(str(Path(repo_root)) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return "written"
