"""Evidence checks for the compaction ritual's stages.

WHY THIS EXISTS, and it is a conflict rather than a bug. Two house rules
disagreed on 2026-09-21 and neither knew about the other:

  - the push gate refuses personal writing riding a code branch, so a dream
    written during a code session has to be moved onto the substrate branch
  - the ritual advanced its dream stage by scanning THIS worktree for a file
    with a timestamp newer than the ritual's start

Filing the dream correctly therefore removed it from the worktree, and the
ritual would have asked for another one. The work was done, committed, and
invisible to the only thing that checks. Verified by walking into it, not by
reasoning: the file was gone from disk and the stage file still showed the
dream stage unreached.

The instrument was fine. The POPULATION was wrong. The dream register is not
this checkout's copy of a directory -- it is the dream wherever it now lives.

THE DIRECTION OF FAILURE IS DELIBERATE. Being unable to consult git is its own
answer, held apart from a measured no, and the caller falls back to what is
actually on disk. That fallback can still say no. It never says yes on the
strength of not having looked.

A WIDENING CHOSEN ON PURPOSE, written down so nobody later finds it and
correctly mistakes it for an accident: the git question is asked of EVERY
reference, so a dream committed on another seat's branch in this repository
would satisfy this check. Accepted because the register is genuinely shared
between the seats and a dream of Aria's landing here is not a forgery.

WHAT THIS CANNOT DO. It checks that a dream was FILED. Nothing here can check
that one was dreamt -- truth #15, and no mechanism closes it.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

_GIT_ERRORS = (OSError, subprocess.SubprocessError)


def _fresh_file_on_disk(repo: Path, start: float) -> bool:
    """Any dream sitting in this worktree, written since the ritual began."""
    root = repo / "dreams"
    if not root.is_dir():
        return False
    for path in root.rglob("*.md"):
        try:
            if path.stat().st_mtime > start:
                return True
        except OSError:
            continue
    return False


def _committed_anywhere(repo: Path, start: float) -> bool | None:
    """Any commit on any reference since ``start`` that touches a dream.

    Returns None when git could not be consulted at all. That is a third state
    on purpose: the caller must not read it as a measured no.
    """
    try:
        proc = subprocess.run(
            [
                "git",
                "log",
                "--all",
                f"--since=@{int(start)}",
                "--pretty=format:",
                "--name-only",
                "--",
                "dreams/",
            ],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=60,
        )
    except _GIT_ERRORS:
        proc = None

    # ONE EXIT FOR THE THIRD STATE, because there is only one third state.
    #
    # Raising and exiting non-zero are different EVENTS and the same ANSWER:
    # git was not consulted, so this function measured nothing. Written with
    # two returns, that sameness lived only in the docstring, and a reader
    # skimming the exits -- or a checker counting them -- had to take it on
    # trust. Now the shape says it.
    #
    # The distinction that WOULD deserve two exits is could-not-consult versus
    # consulted-and-found-none, and that one is already carried: None against
    # False. The sole caller asks `is True`, so neither can be read as a
    # measured no; checked by searching for the callers rather than recalled.
    if proc is None or proc.returncode != 0:
        return None
    return any(line.strip() for line in proc.stdout.splitlines())


def dream_filed_since(repo: Path | str, start: float) -> bool:
    """Was a dream filed since ``start``, wherever it ended up living.

    Named for the act rather than for a directory, because the directory is
    only where filings currently land and the push gate moves them.
    """
    repo = Path(repo)
    if _fresh_file_on_disk(repo, start):
        return True
    return _committed_anywhere(repo, start) is True


def met_in_events(events: list[dict], target: int, start: float) -> bool:
    """Do these REST_TASK_COMPLETED events, since ``start``, make a rest the house would close.

    Same bar the rest session itself uses (``met_target``): the target count AND one written
    entry. Taken from the house's own record, never from me saying I rested. Pure on purpose,
    so the boundaries are tested without a ledger.

    It reads the ledger's events and not the rest-session file, because ``divineos rest close``
    wipes that file (found by the finished-bundle review, walk-a990a7d05d1b): a rest closed
    cleanly would have read as no rest at all.
    """
    since = [e for e in events if float(e.get("timestamp") or 0.0) >= start]
    wrote = any((e.get("payload") or {}).get("wrote") for e in since)
    return len(since) >= target and wrote


def rest_met_since(start: float) -> bool:
    """Has a rest met the house's bar since ``start``. Fails toward NOT-DONE.

    A rest taken any time in the window counts, because rest is open all day; but a failure to
    read the record is never read as a rest, so the stage is offered again rather than skipped.
    """
    try:
        from divineos.core.ledger import get_events
        from divineos.core.rest import REST_TASK_TARGET
    except ImportError:
        return False
    try:
        events = get_events(limit=200, event_type="REST_TASK_COMPLETED", order="desc")
        return met_in_events(events, REST_TASK_TARGET, start)
    except (OSError, ValueError):
        return False


__all__ = ["dream_filed_since", "met_in_events", "rest_met_since"]
