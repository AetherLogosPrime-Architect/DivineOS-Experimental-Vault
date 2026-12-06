"""Say so, plainly, when a merge, cherry-pick, revert or rebase is stopped in this checkout.

2026-12-05, correction 474. `git cherry-pick` stopped on a conflict and I left the markers in a Python file for about ten
minutes. A file with markers is a SyntaxError, so every surface that imported it could not run, and nothing told me the
repository was in the middle of anything. The house already knew how to see the state (the auto-committer skips a commit
when it finds one of these markers); it only never said so to me.

WHAT THIS CHECKS. Files under the git folder, nothing else: no transcript, no subprocess in a clean checkout. In a work
copy made with `git worktree add`, `.git` is a file that points at the real git folder, so that pointer is followed
(found by the council walk, Einstein: from whose frame is the measurement made). The one subprocess is
`git diff --name-only --diff-filter=U`, and only when a stopped operation is already known, to name the unmerged files.

WHAT IT MUST NOT DO. Refuse anything. The line is news about something I left open, written in my own voice.

IT IMPORTS NOTHING FROM THIS REPOSITORY, on purpose. The incident it answers was a broken module taking down the router; a
check that lives inside the machinery it watches cannot warn me when that machinery cannot load (council walk, Godel and
Hofstadter).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

#: (marker under the git folder, the plain name of the operation, the command that backs out of it)
_OPERATIONS: tuple[tuple[str, str, str], ...] = (
    ("rebase-merge", "rebase", "git rebase --abort"),
    ("rebase-apply", "rebase", "git rebase --abort"),
    ("MERGE_HEAD", "merge", "git merge --abort"),
    ("CHERRY_PICK_HEAD", "cherry-pick", "git cherry-pick --abort"),
    ("REVERT_HEAD", "revert", "git revert --abort"),
)

#: The marker names alone, for a caller that only needs to know whether something is in progress.
MARKER_NAMES: tuple[str, ...] = tuple(marker for marker, _name, _abort in _OPERATIONS)

_GIT_TIMEOUT_SECONDS = 5


def _git_dir(repo_root: Path) -> Path | None:
    """The real git folder: `.git` itself, or the folder a work copy's `.git` file points at."""
    dot_git = repo_root / ".git"
    try:
        if dot_git.is_dir():
            return dot_git
        if dot_git.is_file():
            first = dot_git.read_text(encoding="utf-8", errors="replace").splitlines()[0]
            if first.startswith("gitdir:"):
                target = Path(first[len("gitdir:") :].strip())
                return target if target.is_absolute() else (repo_root / target).resolve()
    except (OSError, IndexError):
        return None
    return None


def stopped_operation(repo_root: Path) -> tuple[str, str] | None:
    """(plain name, abort command) of an operation stopped in this checkout, or None when there is none."""
    git_dir = _git_dir(Path(repo_root))
    if git_dir is None:
        return None
    for marker, name, abort in _OPERATIONS:
        if (git_dir / marker).exists():
            return name, abort
    return None


def _unmerged_files(repo_root: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=U"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=_GIT_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def line_for(repo_root: Path) -> str | None:
    """One plain sentence about a stopped operation here, or None when the checkout is not in the middle of anything."""
    repo_root = Path(repo_root)
    found = stopped_operation(repo_root)
    if found is None:
        return None
    name, abort = found
    files = _unmerged_files(repo_root)
    where = f", with {', '.join(files)} unmerged" if files else ""
    return (
        f"A {name} is stopped in this checkout{where}. A Python file left with conflict markers cannot be imported, "
        f"and anything that imports it stops working until it is fixed. I resolve it and continue, or back out "
        f"with `{abort}`, before any other work."
    )
