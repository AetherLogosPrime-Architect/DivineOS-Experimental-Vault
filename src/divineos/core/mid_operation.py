"""Say so, plainly, when a merge, cherry-pick, revert or rebase is stopped in this repository or any work copy of it.

2026-12-05, correction 474. `git cherry-pick` stopped on a conflict and I left the markers in a Python file for about ten
minutes. A file with markers is a SyntaxError, so every surface that imported it could not run, and nothing told me the
repository was in the middle of anything. The house already knew how to see the state (the auto-committer skips a commit
when it finds one of these markers); it only never said so to me.

WHAT THIS CHECKS. Files under the git folder, nothing else: no transcript, no subprocess in a clean repository.
- A work copy made with `git worktree add` has a `.git` FILE that points at its own admin folder, so that pointer is
  followed (council walk, Einstein: from whose frame is the measurement made).
- The stops happen in OTHER work copies than the one a session runs in (Aether, 2026-12-05: four stops, all in one work
  copy, typed as `cd <work copy> && git cherry-pick ...` from a clean session). Every work copy keeps its markers in its
  own admin folder under the common git folder, so one listing of `worktrees/` covers all of them.
- Only when a copy is already known to be stopped is git asked which files are unmerged. A file that was `git add`ed with its
  markers still inside is no longer counted by git, so a text search for the conflict opener names it. That search only
  SHOWS a file; it never decides or blocks anything.

WHAT IT MUST NOT DO. Refuse anything. The line is news about something I left open, written in my own voice.

IT IMPORTS NOTHING FROM THIS REPOSITORY, on purpose. The incident it answers was a broken module taking down the router; a
check that lives inside the machinery it watches cannot warn me when that machinery cannot load (council walk, Godel and
Hofstadter).
"""

from __future__ import annotations

import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

#: (marker under a git admin folder, the plain name of the operation, the command that backs out of it)
_OPERATIONS: tuple[tuple[str, str, str], ...] = (
    ("rebase-merge", "rebase", "git rebase --abort"),
    ("rebase-apply", "rebase", "git rebase --abort"),
    ("MERGE_HEAD", "merge", "git merge --abort"),
    ("CHERRY_PICK_HEAD", "cherry-pick", "git cherry-pick --abort"),
    ("REVERT_HEAD", "revert", "git revert --abort"),
)

_GIT_TIMEOUT_SECONDS = 5
_CONFLICT_OPENER = "^<<<<<<< "


#: A stop younger than this is news and is named; older ones are scratch copies someone walked away from, and naming
#: all of them on every call would be wallpaper (run on 2026-12-05: 13 of 73 work copies sat stopped from days ago).
FRESH_SECONDS = 24 * 3600


@dataclass(frozen=True)
class Stopped:
    where: str  # "this checkout", "the main checkout" or "the work copy `name`"
    path: Path | None  # the working folder, when it can be found
    operation: str
    abort: str
    age_seconds: float  # since the marker file was written

    @property
    def fresh(self) -> bool:
        return self.age_seconds < FRESH_SECONDS


def _git_dir(repo_root: Path) -> Path | None:
    """The git admin folder of this checkout: `.git` itself, or the folder a work copy's `.git` file points at."""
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


def _common_git_dir(git_dir: Path) -> Path:
    """The git folder every work copy shares. A work copy's admin folder names it in a `commondir` file."""
    pointer = git_dir / "commondir"
    try:
        if pointer.is_file():
            return (git_dir / pointer.read_text(encoding="utf-8").strip()).resolve()
    except OSError:
        pass
    return git_dir


def _marker_in(admin: Path) -> tuple[str, str, float] | None:
    """(operation, abort command, age in seconds) of the first stopped-operation marker in an admin folder."""
    for marker, name, abort in _OPERATIONS:
        path = admin / marker
        try:
            written = path.stat().st_mtime
        except OSError:
            continue
        return name, abort, max(0.0, time.time() - written)
    return None


def _work_copy_path(admin: Path) -> Path | None:
    """The working folder of a work copy, from the `gitdir` file in its admin folder (which names `<copy>/.git`)."""
    try:
        text = (admin / "gitdir").read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return Path(text).parent if text else None


def stopped_copies(repo_root: Path) -> list[Stopped]:
    """Every checkout of this repository, the main one and each work copy, that is stopped in the middle of something."""
    git_dir = _git_dir(Path(repo_root))
    if git_dir is None:
        return []
    git_dir = git_dir.resolve()
    common = _common_git_dir(git_dir)
    found: list[Stopped] = []

    marker = _marker_in(common)
    if marker is not None:
        main_path = common.parent if common.name == ".git" else None
        label = "this checkout" if common == git_dir else "the main checkout"
        found.append(Stopped(label, main_path, marker[0], marker[1], marker[2]))

    work_dirs = common / "worktrees"
    try:
        admins = sorted(p for p in work_dirs.iterdir() if p.is_dir())
    except OSError:
        admins = []
    for admin in admins:
        marker = _marker_in(admin)
        if marker is None:
            continue
        path = _work_copy_path(admin)
        label = (
            "this checkout"
            if admin.resolve() == git_dir
            else f"the work copy `{path.name if path else admin.name}`"
        )
        found.append(Stopped(label, path, marker[0], marker[1], marker[2]))
    return found


def _git_lines(path: Path, *args: str) -> list[str]:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=path,
            capture_output=True,
            text=True,
            timeout=_GIT_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def _unmerged_files(path: Path | None) -> list[str]:
    """Files git still counts as unmerged; and, when it counts none, files that still carry a conflict opener."""
    if path is None or not path.is_dir():
        return []
    named = _git_lines(path, "diff", "--name-only", "--diff-filter=U")
    if named:
        return named
    return _git_lines(path, "grep", "-l", "-e", _CONFLICT_OPENER)


def line_for(repo_root: Path) -> str | None:
    """Plain sentences about anything stopped in this repository or its work copies, or None when nothing is."""
    stopped = stopped_copies(Path(repo_root))
    if not stopped:
        return None
    parts: list[str] = []
    fresh = [item for item in stopped if item.fresh]
    for item in fresh:
        files = _unmerged_files(item.path)
        with_files = f", with {', '.join(files)} unmerged" if files else ""
        parts.append(f"A {item.operation} is stopped in {item.where}{with_files}.")
    old = len(stopped) - len(fresh)
    if old:
        plural = "copy is" if old == 1 else "copies are"
        parts.append(
            f"{old} older work {plural} also stopped from before today (`git worktree list` shows them); "
            "those are scratch copies to abort or finish when I get to them."
        )
    if not fresh:
        return " ".join(parts)
    aborts = {item.abort for item in fresh}
    way_out = (
        f"`{next(iter(aborts))}`"
        if len(aborts) == 1
        else "the matching abort command, run inside that copy"
    )
    parts.append(
        "A Python file left with conflict markers cannot be imported, and anything that imports it stops working "
        f"until it is fixed. I resolve it and continue, or back out with {way_out}, before any other work."
    )
    return " ".join(parts)
