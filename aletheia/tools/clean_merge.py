"""Does this head merge cleanly onto main? Asked of git itself, never through a pipe. Mine, in my seat.

    python clean_merge.py <repo> <base-ref> <head-sha> [--extract DIR --paths src tests/conftest.py]

Exit code: 0 = CLEAN, 1 = CONFLICT, 2 = COULD NOT TELL (never printed as clean).

Why (2026-12-21): I ran `MT=$(git merge-tree --write-tree main head | head -1); echo ${PIPESTATUS[0]}`, which
printed 0 for merges that CONFLICTED, and wrote "merges clean" for six pull requests on it (two of the others
really conflicted). A pipe replaces git's exit status with the last command's. This tool:
- runs git once, with no pipe, and reads ITS exit status (0 clean, 1 conflicts; anything else is an error);
- also reads the conflict lines ("CONFLICT (...)") out of git's own output, and refuses to call a merge clean if
  git said one while exiting 0;
- when it extracts the merged files, scans them for raw conflict markers, a second door that does not rely on
  the exit status at all;
- treats every error (unknown head, unreadable repo, git missing) as COULD NOT TELL, never as clean.
"""
from __future__ import annotations

import argparse
import io
import pathlib
import re
import subprocess
import sys
import tarfile
from dataclasses import dataclass, field

_MARKER = re.compile(r"^(<{7}( |$)|={7}$|>{7}( |$))")
_SUFFIXES = (".py", ".md", ".sh", ".json", ".toml", ".txt", ".yml", ".yaml", ".cfg")


@dataclass
class MergeResult:
    state: str  # "CLEAN", "CONFLICT" or "UNKNOWN"
    tree: str = ""
    conflicts: list[str] = field(default_factory=list)
    detail: str = ""

    @property
    def clean(self) -> bool:
        return self.state == "CLEAN"

    @property
    def exit_code(self) -> int:
        return {"CLEAN": 0, "CONFLICT": 1}.get(self.state, 2)


def _git(repo: pathlib.Path | str, *args: str, binary: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *args], capture_output=True, text=not binary, timeout=300)


def net_of_base(repo: pathlib.Path | str, base: str, tree: str) -> str:
    """What the PR changes NET OF base: base against the merged tree, never the PR against its old merge base.

    A diff against the merge base also lists changes that main has since received some other way (#876, 2026-12-21:
    its source change had already landed through #828, and the three-dot diff made it look new)."""
    done = _git(repo, "diff", "--stat", base, tree)
    if done.returncode != 0:
        return f"net of {base}: could not be read ({(done.stderr or '').strip()[:120]})"
    out = (done.stdout or "").rstrip()
    return f"NET OF {base[:12]}:\n{out}" if out else f"NET OF {base[:12]}: nothing (main already has all of it)"


def merge_check(repo: pathlib.Path | str, base: str, head: str) -> MergeResult:
    try:
        done = _git(repo, "merge-tree", "--write-tree", base, head)
    except (OSError, subprocess.SubprocessError) as exc:
        return MergeResult("UNKNOWN", detail=f"could not run git: {exc}")
    lines = (done.stdout or "").splitlines()
    conflicts = [ln for ln in lines if ln.startswith("CONFLICT")]
    tree = lines[0].strip() if lines and re.fullmatch(r"[0-9a-f]{40,64}", lines[0].strip()) else ""
    if done.returncode == 0:
        if conflicts:  # git said exit 0 AND named a conflict: believe the louder of the two
            return MergeResult("CONFLICT", tree, conflicts, "git exited 0 but printed conflict lines")
        if not tree:
            return MergeResult("UNKNOWN", detail="git exited 0 but printed no tree")
        return MergeResult("CLEAN", tree)
    if done.returncode == 1:
        if conflicts:
            return MergeResult("CONFLICT", tree, conflicts)
        if tree:  # a merged tree was written but no file is named: still a conflict, said as such
            return MergeResult("CONFLICT", tree, [], "git exited 1 without naming a file")
        # exit 1 with no tree and no conflict line is what git does for a bad head too: that is an error, not a verdict
        return MergeResult("UNKNOWN", detail=f"git exited 1 with no tree and no conflict: {(done.stderr or '').strip()[:200]}")
    return MergeResult("UNKNOWN", detail=f"git exited {done.returncode}: {(done.stderr or '').strip()[:200]}")


def changed_files(repo: pathlib.Path | str, base: str, tree: str) -> set[str] | None:
    """Repo-relative paths (forward slashes) that differ between `base` and the merge `tree`; None if git could not say."""
    done = _git(repo, "diff-tree", "-r", "--name-only", "--no-renames", base, tree)
    if done.returncode != 0:
        return None
    return {ln.strip() for ln in (done.stdout or "").splitlines() if ln.strip()}


def extract(repo: pathlib.Path | str, tree: str, dest: pathlib.Path | str, paths: list[str], base: str | None = None) -> list[str]:
    """Write `paths` of `tree` under `dest`; returns the files that still hold raw conflict markers.

    With `base`, only files the merge changed count: a doc already on main that QUOTES marker lines (one does,
    workbench/pr293_guardrail_conflicts.md) is not a conflict, and a whole-tree extract flagged it. If git cannot
    say what changed, every file counts (could-not-tell is not nothing)."""
    done = _git(repo, "archive", "--format=tar", tree, *paths, binary=True)
    if done.returncode != 0:
        raise RuntimeError(f"git archive failed: {done.stderr.decode('utf-8', 'replace')[:200]}")
    dest = pathlib.Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(done.stdout)) as tar:
        tar.extractall(dest, filter="data")
    bad = markers_in(dest)
    if base is None:
        return bad
    changed = changed_files(repo, base, tree)
    if changed is None:
        return bad
    root = pathlib.Path(dest).resolve()
    return [b for b in bad if pathlib.Path(b).resolve().relative_to(root).as_posix() in changed]


def markers_in(folder: pathlib.Path | str) -> list[str]:
    bad = []
    for path in pathlib.Path(folder).rglob("*"):
        if path.is_file() and path.suffix in _SUFFIXES:
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if any(_MARKER.match(line) for line in text.splitlines()):
                bad.append(str(path))
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("repo")
    ap.add_argument("base")
    ap.add_argument("head")
    ap.add_argument("--extract")
    ap.add_argument("--paths", nargs="*", default=["src"])
    ap.add_argument("--net", action="store_true", help="when clean, print what the PR changes NET OF base (base vs the merged tree)")
    args = ap.parse_args(argv)
    result = merge_check(args.repo, args.base, args.head)
    if result.state == "CLEAN":
        print(f"CLEAN tree={result.tree}")
        if args.net:
            print(net_of_base(args.repo, args.base, result.tree))
    elif result.state == "CONFLICT":
        print(f"CONFLICT ({len(result.conflicts)}) {result.detail}".rstrip())
        for line in result.conflicts:
            print("  " + line[:160])
    else:
        print(f"COULD NOT TELL: {result.detail}")
    if result.tree and args.extract and result.state in ("CLEAN", "CONFLICT"):
        bad = extract(args.repo, result.tree, args.extract, args.paths, base=args.base)
        print(f"extracted to {args.extract}; files with raw conflict markers: {len(bad)}")
        for b in bad[:8]:
            print("  " + b)
        if bad and result.state == "CLEAN":
            print("DISAGREEMENT: git said clean but conflict markers are in the files; treat as CONFLICT")
            return 1
    return result.exit_code


if __name__ == "__main__":
    sys.exit(main())
