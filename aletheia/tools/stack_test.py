"""Do these pull requests still pass TOGETHER on today's main? Mine, in my seat; loads nothing from the house.

    python stack_test.py --repo <house clone> --base origin/main --heads <sha> <sha> ... \
        --python <venv python> [--needles command_parsing push_detection] [--workdir DIR] [--jobs 4]

Each head passed its own tests against ITS OWN cut of main; two of them can still break each other, or break
a test main has gained since. This combines them with git plumbing only (no branch, no worktree), extracts the
WHOLE tree, and runs the tests that touch the changed modules on plain main (the control) and on the stack.

Lessons from 2026-12-21, each one a wrong number I almost reported:
- THE WHOLE TREE, NOT src+tests: tests read `.claude/hooks`, `setup`, docs. A partial extract gave 50 false failures.
- A RUN THAT PRINTS NO SUMMARY LINE GIVES NO NUMBER. "no tests ran" and "file not found" must never read as
  "0 failures": my first control did exactly that, twice. No summary = COULD NOT TELL (exit 2).
- THE CONTROL RUNS ONLY THE FILES THAT EXIST ON MAIN (a new PR's own test file does not), and the stack runs all.
- ONLY A FAILURE THAT IS NEW IN THE STACK IS ABOUT THE PULL REQUESTS: ids failing on both are main's own.
- A COMBINATION THAT DOES NOT MERGE STOPS THE RUN, naming the head that broke it.
Exit: 0 combined cleanly, no new failures; 1 a conflict or a new failure; 2 could not tell.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import io
from dataclasses import dataclass, field

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clean_merge  # noqa: E402

_SUMMARY = re.compile(r"(?:(\d+) failed)?,? ?(?:(\d+) passed)?(?:, (\d+) skipped)?(?:, (\d+) errors?)?.* in [\d.]+s")


class NoSummary(RuntimeError):
    """The test run printed no result line: it gives no number."""


@dataclass
class Counts:
    passed: int = 0
    failed: int = 0
    errors: int = 0


def parse_summary(output: str) -> Counts:
    """Counts from pytest's last result line. 'no tests ran', a missing file and a crash raise NoSummary."""
    line = None
    for candidate in output.splitlines():
        if re.search(r"\bin [\d.]+s\b", candidate) and re.search(r"\b(passed|failed|error|errors)\b", candidate):
            line = candidate
    if line is None:
        raise NoSummary("no result line in the test output (the run did not run, or crashed): " + output.strip()[-200:])
    nums = {k: 0 for k in ("passed", "failed", "error", "errors")}
    for count, word in re.findall(r"(\d+) (passed|failed|errors?)", line):
        nums["error" if word.startswith("error") else word] += int(count)
    return Counts(nums["passed"], nums["failed"], nums["error"])


def failing_ids(output: str) -> set[str]:
    return {re.sub(r" - .*", "", m.strip()) for m in re.findall(r"^((?:FAILED|ERROR) \S.*)$", output, re.M)}


def select_files(root: pathlib.Path, needles: list[str]) -> list[str]:
    hits = []
    for path in sorted((root / "tests").glob("test_*.py")):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if any(n in text for n in needles):
            hits.append(path.relative_to(root).as_posix())
    return hits


@dataclass
class Report:
    state: str  # OK, NEW FAILURES, DOES NOT COMBINE, COULD NOT TELL
    detail: str = ""
    main: Counts | None = None
    stack: Counts | None = None
    new_failures: list[str] = field(default_factory=list)
    stack_files: int = 0
    main_files: int = 0

    @property
    def exit_code(self) -> int:
        return {"OK": 0, "NEW FAILURES": 1, "DOES NOT COMBINE": 1}.get(self.state, 2)


def _git(repo, *args, env=None, binary=False):
    return subprocess.run(["git", "--no-optional-locks", "-C", str(repo), *args], capture_output=True, text=not binary, env=env, timeout=600)


def combine(repo, base: str, heads: list[str]) -> tuple[str | None, str]:
    """(stack commit, '') or (None, why not). Objects only: no branch, no worktree, nothing checked out."""
    env = dict(os.environ, GIT_AUTHOR_NAME="stack", GIT_AUTHOR_EMAIL="s@e.invalid", GIT_COMMITTER_NAME="stack", GIT_COMMITTER_EMAIL="s@e.invalid")
    cur = _git(repo, "rev-parse", base).stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40,64}", cur):
        return None, f"base {base!r} is not a commit"
    for head in heads:
        full = _git(repo, "rev-parse", head).stdout.strip()
        if not re.fullmatch(r"[0-9a-f]{40,64}", full):
            return None, f"head {head!r} is not a commit"
        merge = clean_merge.merge_check(repo, cur, full)
        if merge.state == "CONFLICT":
            return None, f"{head[:9]} conflicts with main plus the heads before it: " + "; ".join(merge.conflicts[:3])
        if merge.state != "CLEAN":
            return None, f"could not tell whether {head[:9]} combines: {merge.detail}"
        done = _git(repo, "commit-tree", merge.tree, "-p", cur, "-p", full, "-m", f"stack {head[:9]}", env=env)
        if done.returncode != 0:
            return None, f"could not write the combined commit: {done.stderr.strip()[:150]}"
        cur = done.stdout.strip()
    return cur, ""


def extract_whole(repo, commit: str, dest: pathlib.Path) -> None:
    if dest.exists():
        shutil.rmtree(dest, onexc=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    dest.mkdir(parents=True)
    done = _git(repo, "archive", "--format=tar", commit, binary=True)
    if done.returncode != 0:
        raise RuntimeError("git archive failed: " + done.stderr.decode("utf-8", "replace")[:200])
    with tarfile.open(fileobj=io.BytesIO(done.stdout)) as tar:
        tar.extractall(dest, filter="data")
    # Some tests ask git which files are tracked. Without a repository they fail for MY reason, not the pull request's
    # (2026-12-24: test_the_exempt_mansion_can_never_carry_tracked_code read as a new failure of the stack).
    for args in (["init", "-q"], ["add", "-A", "-f"]):
        made = subprocess.run(["git", "-C", str(dest), *args], capture_output=True, text=True)
        if made.returncode != 0:
            raise RuntimeError(f"git {args[0]} failed in the extracted tree: {made.stderr[:200]}")


def file_args(files: list[str], where: pathlib.Path) -> list[str]:
    """The test files as pytest arguments, through an @file when they would not fit on a Windows command line."""
    if sum(len(f) + 1 for f in files) < 20000:
        return list(files)
    listing = where / f"pytest_files_{os.getpid()}.txt"
    listing.write_text("\n".join(files), encoding="utf-8", newline="\n")
    return [f"@{listing}"]


def run_tests(tree: pathlib.Path, files: list[str], python: str, jobs: int, timeout: int = 1800) -> tuple[Counts, set[str], str]:
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(tree / "src"), str(tree / "scripts")]), PYTHONDONTWRITEBYTECODE="1")
    cmd = [python, "-m", "pytest", *file_args(files, tree.parent), "-q", "-p", "no:cacheprovider", "--no-header", "-rfE"]
    if jobs > 1:
        cmd += ["-n", str(jobs)]
    done = subprocess.run(cmd, cwd=str(tree), env=env, capture_output=True, text=True, timeout=timeout)
    out = done.stdout + done.stderr
    return parse_summary(out), failing_ids(out), out


def stack_test(repo, base: str, heads: list[str], python: str, needles: list[str], workdir: pathlib.Path, jobs: int = 4) -> Report:
    commit, why = combine(repo, base, heads)
    if commit is None:
        return Report("DOES NOT COMBINE" if "conflicts" in why else "COULD NOT TELL", why)
    base_commit = _git(repo, "rev-parse", base).stdout.strip()
    main_tree, stack_tree = workdir / "main", workdir / "stack"
    extract_whole(repo, base_commit, main_tree)
    extract_whole(repo, commit, stack_tree)
    marked = clean_merge.markers_in(stack_tree / "src") + clean_merge.markers_in(stack_tree / "tests")
    if marked:
        return Report("DOES NOT COMBINE", f"raw conflict markers in the combined files: {marked[:3]}")
    stack_files = select_files(stack_tree, needles)
    main_files = [f for f in stack_files if (main_tree / f).is_file()]
    if not stack_files:
        return Report("COULD NOT TELL", f"no test file mentions any of {needles}: nothing to run")
    try:
        main_counts, main_fail, _ = run_tests(main_tree, main_files, python, jobs)
        stack_counts, stack_fail, _ = run_tests(stack_tree, stack_files, python, jobs)
    except NoSummary as exc:
        return Report("COULD NOT TELL", str(exc))
    new = sorted(stack_fail - main_fail)
    state = "NEW FAILURES" if new else "OK"
    return Report(state, "", main_counts, stack_counts, new, len(stack_files), len(main_files))


def render(r: Report) -> str:
    lines = [f"{r.state}: {r.detail}".rstrip(": ")]
    if r.main and r.stack:
        lines.append(f"plain main (control): {r.main.passed} passed, {r.main.failed} failed, {r.main.errors} errors in {r.main_files} files")
        lines.append(f"the stack:            {r.stack.passed} passed, {r.stack.failed} failed, {r.stack.errors} errors in {r.stack_files} files")
        lines.append(f"new tests the heads bring: {r.stack.passed + r.stack.failed + r.stack.errors - (r.main.passed + r.main.failed + r.main.errors)}")
        lines += [f"  NEW FAILURE: {i}" for i in r.new_failures[:15]]
    return "\n".join(lines)


def full_python(python: str) -> str:
    """The tests run from inside the merged copy, so a short address to the engine is not found there (2026-12-24, twice in
    one afternoon: the engine, then the work folder). A bare command name is left for the system to look up."""
    path = pathlib.Path(python)
    return str(path.resolve()) if path.exists() else python


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--heads", nargs="+", required=True)
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--needles", nargs="+", required=True, help="module names: tests that mention any are run")
    ap.add_argument("--workdir", default=str(pathlib.Path.cwd() / "stack_work"))
    ap.add_argument("--jobs", type=int, default=4)
    args = ap.parse_args(argv)
    report = stack_test(args.repo, args.base, args.heads, full_python(args.python), args.needles, pathlib.Path(args.workdir).resolve(), args.jobs)
    print(render(report))
    return report.exit_code


if __name__ == "__main__":
    sys.exit(main())
