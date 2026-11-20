"""The build door holds when it should, whether or not the shared shell library loads.

Moved from test_the_doorman_holds_without_its_library.py when the work-item doorman became one of the three voices of
build-door.sh (2026-11-20, walk-d066c5d28d0e). The invariant is the same one it was written for: the library decides
nothing (it prints the footer after a refusal and starts the timing record), so a library that would not load must
cost the footer and never the hold, and exit 0 is ALLOW (walk-126cf863fe02).

HOW THE DECISION IS MADE REAL. With no library the hook cannot ask it for a python, so it falls back to a python on PATH
that proves it can import the door. A stand-in ``python`` placed first on PATH answers hold or pass to that import probe
and to the door itself. That replaces the DEPENDENCY; the hook, which is what changed, runs for real. With the library
present the hook uses the real python and the real door, so that case runs a payload that always passes (a Read) and
checks the timing record, which hook_firing_map reads and would call a working door SILENT without.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
HOOK = REPO_ROOT / ".claude" / "hooks" / "build-door.sh"
HOLD, PASS = 2, 0
PAYLOAD = json.dumps({"tool_name": "Write", "tool_input": {"file_path": "src/x.py"}})
READ_PAYLOAD = json.dumps({"tool_name": "Read", "tool_input": {"file_path": "README.md"}})


def _git_bash() -> str:
    """A bash PROVEN to run a script -- asked to exit 7, and it must say 7.

    Found beside git rather than by name: by name on Windows, the search order can reach the WSL stub, which runs
    nothing and fails every case the same way, so any comparison between two runs would pass against anything.
    """
    candidates = []
    git = shutil.which("git")
    if git:
        here = Path(git)
        candidates += [here.parents[1] / "bin" / "bash.exe", here.parents[2] / "bin" / "bash.exe"]
    found = shutil.which("bash")
    if found:
        candidates.append(Path(found))
    for c in candidates:
        if c.is_file():
            probe = subprocess.run([str(c), "-c", "exit 7"], capture_output=True, check=False)
            if probe.returncode == 7:
                return str(c)
    pytest.skip("no bash here can be shown to run a script")
    return ""


@pytest.fixture
def standin(tmp_path: Path) -> Path:
    """A ``python`` (and ``python3``) that answers the import probe with 0 and the door with a chosen exit code."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    body = (
        "#!/usr/bin/env bash\n"
        'if [ "$1" = "-c" ]; then exit 0; fi\n'
        "cat >/dev/null\n"
        'if [ "${STANDIN_RC:-0}" = "2" ]; then echo "HELD by the stand-in"; fi\n'
        'exit "${STANDIN_RC:-0}"\n'
    )
    for name in ("python", "python3"):
        script = bin_dir / name
        script.write_text(body, encoding="utf-8")
        script.chmod(0o755)
    return bin_dir


def _env(standin_dir: Path, tmp_path: Path, *, answer: int, library: bool) -> dict[str, str]:
    env = dict(os.environ)
    env["STANDIN_RC"] = str(answer)
    env["HOME"] = str(tmp_path / "home")
    if not library:
        env["PATH"] = str(standin_dir) + os.pathsep + env.get("PATH", "")
        # tmp_path is NOT outside the repo: conftest puts pytest's basetemp under <repo>/tmp/pytest, so git climbed
        # from tmp_path to the real root and the library loaded anyway. The ceiling is the PARENT: git starts in
        # tmp_path and is only refused a chdir *into* a ceiling (Aether, station four on #545, 2026-09-25).
        env["GIT_CEILING_DIRECTORIES"] = tmp_path.parent.as_posix()
    return env


def _run(standin_dir: Path, tmp_path: Path, *, answer: int, library: bool, payload: str = PAYLOAD):
    env = _env(standin_dir, tmp_path, answer=answer, library=library)
    cwd = REPO_ROOT if library else tmp_path
    return subprocess.run(
        [_git_bash(), str(HOOK)],
        input=payload,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(cwd),
        env=env,
        check=False,
    )


def test_the_no_library_case_really_has_no_library(standin: Path, tmp_path: Path) -> None:
    """THE PRECONDITION, proven rather than assumed: if git still finds the repository from the no-library directory,
    the library loads and every no-library test below is testing the other case."""
    env = _env(standin, tmp_path, answer=PASS, library=False)
    found = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=str(tmp_path),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert found.returncode != 0, (
        f"git still finds a repository from the no-library directory ({found.stdout.strip()}), "
        "so the library would load and the no-library tests would be blind"
    )


def test_the_hook_loads_its_library_without_a_fail_open_exit() -> None:
    """The line that made the old doorman a permission: `source ... || exit 0` above the refusal."""
    text = HOOK.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.lstrip().startswith(("source ", ". ")):
            assert "|| exit 0" not in line, line


def test_the_build_door_is_off_the_fail_soft_baseline() -> None:
    """While a refusing hook stays listed the refusal-order checker tolerates it, and a slide back to `|| exit 0`
    would pass silently. The door must never be on the list, and neither may the two old ones it replaced."""
    baseline = REPO_ROOT / "scripts" / "refusal_behind_failsoft_baseline.txt"
    names = [
        ln.strip()
        for ln in baseline.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.lstrip().startswith("#")
    ]
    for name in (
        "build-door.sh",
        "work-item-doorman.sh",
        "reach-check-doorman.sh",
        "verify-before-build-signal.sh",
    ):
        assert name not in names


def test_a_hold_is_still_a_hold_without_the_library(standin: Path, tmp_path: Path) -> None:
    """THE FAULT. If the library cannot find a python for the hook, a held call must still be held."""
    out = _run(standin, tmp_path, answer=HOLD, library=False)
    assert out.returncode == HOLD, (
        "the door let a held tool call through because a library it only uses for its footer would not load:\n"
        f"{out.stderr[-400:]}"
    )
    assert "HELD by the stand-in" in out.stderr


def test_a_pass_is_still_a_pass_without_the_library(standin: Path, tmp_path: Path) -> None:
    """THE OTHER DIRECTION. A door that refuses everything once its library vanishes would wedge the session,
    including the edit that repairs it."""
    assert _run(standin, tmp_path, answer=PASS, library=False).returncode == PASS


def test_no_python_at_all_says_so_loudly_and_stands_aside(tmp_path: Path) -> None:
    """Nothing can run the door: the hook stands aside AND says none of the three voices checked this action."""
    empty = tmp_path / "empty_bin"
    empty.mkdir()
    env = _env(empty, tmp_path, answer=PASS, library=False)
    # A PATH holding only the bash that runs the script and the standard tools, no python of any kind.
    bash = _git_bash()
    env["PATH"] = str(Path(bash).parent) + os.pathsep + str(Path(bash).parents[1] / "usr" / "bin")
    out = subprocess.run(
        [bash, str(HOOK)],
        input=PAYLOAD,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(tmp_path),
        env=env,
        check=False,
    )
    assert out.returncode == PASS
    assert "NOT RUNNING" in out.stderr and "none of the three build voices" in out.stderr


def test_a_pass_with_the_library_writes_the_timing_record(standin: Path, tmp_path: Path) -> None:
    """The reason the load stays at the top: hook_firing_map reads this log and would report a working door as
    SILENT if passes stopped writing it. A Read always passes, so this runs the real door on real state."""
    out = _run(standin, tmp_path, answer=PASS, library=True, payload=READ_PAYLOAD)
    assert out.returncode == PASS, out.stderr[-400:]
    log = tmp_path / "home" / ".divineos" / "hook_timing.jsonl"
    assert log.is_file(), "no timing record was written on a pass"
    assert "build-door" in log.read_text(encoding="utf-8", errors="replace")
