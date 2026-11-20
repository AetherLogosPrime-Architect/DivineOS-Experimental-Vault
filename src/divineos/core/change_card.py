"""A read-only card about the files a change touches: how their recent history reads.

Dad 2026-11-20: the council has no floor; how many eyes a change gets is judged from DATA the house hands
me, never a quota (docs/drafts/council_needs_no_floor_overkill_and_underkill_judged_from_data_draft_2026-11-20.md).
The first replay over fifty changes to src/divineos found ONE number worth reading: a file with more
follow-up touches and fixes behind it was likelier to be touched, and fixed, again (shuffled-label chance
0.02 and 0.000). Blast radius and branch-node count did not beat chance, so they are not on this card.

IT SHOWS, IT DOES NOT DECIDE, and nothing reads it yet. It prints numbers with their sample size, and says
"too few to read" when the history is short. MIN_READABLE is a starting value with no evidence behind it, not a
measured threshold. "Fix" means the commit subject contains the whole word fix, fixes, fixed, fixing, hotfix,
revert or repair in some form, and nothing more: it is a RECALL-ONLY label (subjects are written by us, many
changes are named in plain sentences without the word, and automatic checkpoints carry "work in progress"), so
it undercounts and mostly measures how a title is worded. It is used to measure and never to judge or block
(his rule against phrase-list judges).

Shaped by walk-2cbc1cfed237 (the ref and its tip date are printed, merged history only, a path outside the scope
prints "no data" and never zero, touches are commits and not size) and by walk-6b32de78e4aa after Aria's read
(2026-11-20): a new, moved or split file prints "new here" and never a zero that reads as quiet; the fix match is
whole words so "fixture" is not a fix; a directory is never a file; every count prints its sample size; and age
and centrality both inflate a count, so it is a reason to look and never a ranking. It cannot tell a new file from
a moved one (git sees a rename as new) and says so rather than following renames.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

WINDOW = 50  # how many recent commits to src/divineos the history is read from
MIN_READABLE = 20  # starting value, no evidence behind it: fewer commits than this and the numbers are not read
SCOPE = "src/divineos"  # the only paths whose history is read
_FIXISH = re.compile(
    r"\b(fix|fixes|fixed|fixing|hotfix|revert|reverts|reverted|repair|repairs|repaired)\b", re.I
)


class CardError(Exception):
    """git could not answer. An unreadable history is never an empty one."""


@dataclass(frozen=True)
class FileCard:
    path: str
    # "out-of-scope": its history is not read here (NO data, not zero); "not-on-ref": new, moved or split, no merged
    # history yet; "quiet-in-window": a file on the ref, untouched in the window; "read": touched in the window.
    state: str
    touches: int  # commits among the window that touched this file
    fix_named: (
        int  # of those, how many have the whole word fix/revert/repair in the subject (recall-only)
    )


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


def _is_file_on_ref(repo: Path, ref: str, path: str) -> bool:
    """Is this path a FILE on the ref? A folder is not one (cat-file -e would say yes), and a missing path is
    new, moved or split, never an unreadable repo."""
    r = subprocess.run(
        ["git", "-C", str(repo), "cat-file", "-t", f"{ref}:{path}"],
        capture_output=True,
        text=True,
    )
    return r.returncode == 0 and r.stdout.strip() == "blob"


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
            cards.append(FileCard(path, state="out-of-scope", touches=0, fix_named=0))
            continue
        hit = [subject for subject, touched in commits if path in touched]
        if hit:
            state = "read"
        elif _is_file_on_ref(repo, ref, path):
            state = "quiet-in-window"
        else:
            state = "not-on-ref"
        cards.append(
            FileCard(
                path,
                state=state,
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
        if f.state == "out-of-scope":
            lines.append(
                f"  {f.path}: no data, its history is not read here (that is not the same as quiet)."
            )
        elif f.state == "not-on-ref":
            lines.append(
                f"  {f.path}: new here, no merged history. That is a reason to look at where it came from, "
                "never a sign it is safe: it may be new, moved or split, and the file it came from may carry the history."
            )
        elif f.state == "quiet-in-window":
            lines.append(
                f"  {f.path}: quiet in this window, a file on {card.ref} untouched in the last {card.window} commits."
            )
        else:
            lines.append(
                f"  {f.path}: touched by {f.touches} of the last {card.window} commit(s), "
                f"{f.fix_named} with the word fix, repair or revert in the subject."
            )
    lines.append(
        "A touch is a commit, not a size: a one-word edit and a rewrite count the same. The fix count only reads "
        "commit subjects, so it undercounts: changes are often named in plain sentences without the word. Age and "
        "centrality both inflate a count, since an older file has had more time to be touched and a hub file has more "
        "passing through it, so this is not a risk score or a ranking. In a first look over fifty changes, a file with "
        "more fixes behind it was likelier to need one again; that is a reason to look, not a verdict, and a busy file "
        "is not the same as a broken one."
    )
    return "\n".join(lines)
