"""A read-only card about the files a change touches: how their recent history reads.

Dad 2026-11-20: the council has no floor; how many eyes a change gets is judged from DATA the house hands
me, never a quota (docs/drafts/council_needs_no_floor_overkill_and_underkill_judged_from_data_draft_2026-11-20.md).
The first replay over fifty changes to src/divineos found ONE number worth reading: a file with more
follow-up touches and fixes behind it was likelier to be touched, and fixed, again (shuffled-label chance
0.02 and 0.000). Blast radius and branch-node count did not beat chance, so they are not on this card.

IT SHOWS, IT DOES NOT DECIDE, and nothing reads it yet. It prints numbers with their sample size, and says
"too few to read" when the history is short. "Fix" in a message is a RECALL-ONLY label (subjects are written
by us, and automatic checkpoints carry "work in progress"); it is used to measure and never to judge or block
(his rule against phrase-list judges). walk-2cbc1cfed237 shaped four things below: the ref and its tip date
are printed, it says it reads merged history only, a path outside the history scope prints "no data" and never
zero, and it says touches are commits and not size.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

WINDOW = 50  # how many recent commits to src/divineos the history is read from
MIN_READABLE = 20  # fewer commits than this in the window and the numbers are not read
SCOPE = "src/divineos"  # the only paths whose history is read
_FIXISH = re.compile(r"\b(fix|revert|repair|hotfix)\w*", re.I)


class CardError(Exception):
    """git could not answer. An unreadable history is never an empty one."""


@dataclass(frozen=True)
class FileCard:
    path: str
    in_scope: bool  # False: its history is not read here, so there is NO data, which is not zero
    touches: int  # commits among the window that touched this file
    fix_named: int  # of those, how many have fix/revert/repair in the subject (recall-only label)


@dataclass(frozen=True)
class Card:
    files: list[FileCard]
    window: int  # commits actually read
    readable: bool  # window reached MIN_READABLE
    ref: str
    tip_date: str  # when the ref's tip was committed, so a stale ref shows


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode != 0:
        raise CardError(f"git {' '.join(args[:2])} failed: {r.stderr.strip()[:200]}")
    return r.stdout


def card_for(paths: list[str], repo: Path, ref: str = "origin/main", window: int = WINDOW) -> Card:
    """The history card for ``paths`` over the last ``window`` commits to src/divineos on ``ref``."""
    tip_date = _git(repo, "log", ref, "-n1", "--format=%cs").strip()
    log = _git(
        repo,
        "log",
        ref,
        "--no-merges",
        f"-n{window}",
        "--format=%x00%s",
        "--name-only",
        "--",
        SCOPE,
    )
    commits: list[tuple[str, set[str]]] = []
    for block in log.split("\x00"):
        if not block.strip():
            continue
        subject, _, rest = block.partition("\n")
        commits.append((subject, {p for p in rest.split() if p}))
    cards = []
    for path in paths:
        if not path.startswith(SCOPE + "/"):
            cards.append(FileCard(path, in_scope=False, touches=0, fix_named=0))
            continue
        hit = [subject for subject, touched in commits if path in touched]
        cards.append(
            FileCard(
                path,
                in_scope=True,
                touches=len(hit),
                fix_named=sum(1 for s in hit if _FIXISH.search(s)),
            )
        )
    return Card(
        files=cards,
        window=len(commits),
        readable=len(commits) >= MIN_READABLE,
        ref=ref,
        tip_date=tip_date,
    )


def render(card: Card) -> str:
    """Plain lines for a person: numbers with their sample size, never a verdict."""
    lines = [
        f"Change card: history of {len(card.files)} file(s), read from the last {card.window} merged "
        f"commits to {SCOPE} on {card.ref} (its newest is from {card.tip_date}).",
        "This is merged history only: work on an unmerged branch is not in it. It is not wired into any gate or choice.",
    ]
    if not card.readable:
        lines.append(
            f"Too few to read: only {card.window} commit(s) of history, need {MIN_READABLE}. "
            "Nothing below should move how many eyes this change gets."
        )
    for f in card.files:
        if not f.in_scope:
            lines.append(
                f"  {f.path}: no data, its history is not read here (that is not the same as quiet)."
            )
        else:
            lines.append(
                f"  {f.path}: touched by {f.touches} commit(s) in that history, {f.fix_named} of them named as a fix."
            )
    lines.append(
        "A touch is a commit, not a size: a one-word edit and a rewrite count the same. The fix label is read "
        "from commit subjects and is only a recall aid. In a first look over fifty changes, a file with more fixes "
        "behind it was likelier to need one again; that is a reason to look, not a verdict, and a busy file is "
        "not the same as a broken one."
    )
    return "\n".join(lines)
