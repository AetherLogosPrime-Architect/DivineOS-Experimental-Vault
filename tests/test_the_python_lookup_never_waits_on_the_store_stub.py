"""find_divineos_python never hands a hook to the Windows Store python stub and never waits unbounded.

Aria 2026-11-20 (letter 1103), checked the same day: a checkout with an EMPTY .venv falls through to pass 2, whose
candidates end with `command -v python3`, which on this machine is the Microsoft Store redirector under WindowsApps. After
a Windows Update it HANGS instead of failing fast, nothing timed out, and each hook that needed python waited until the
harness cut it: the stall bursts in hook_timing.jsonl. Draft:
docs/drafts/the_hooks_python_lookup_never_waits_on_the_store_stub_draft_2026-11-20.md; walk walk-b1e3aa29ed20.

THE DECISIVE TEST is the marker: the fake stub touches a file if it is ever EXECUTED, so "skipped by path before it is
run" (Hofstadter) is proved, not inferred from the lookup merely being fast.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LIB = REPO_ROOT / ".claude" / "hooks" / "_lib.sh"
SLOW = 60


def _git_bash() -> str:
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
def scratch(tmp_path: Path):
    """A checkout with the real _lib.sh, no venv, and a fake Store stub first on PATH that records being run."""
    repo = tmp_path / "scratch"
    (repo / ".claude" / "hooks").mkdir(parents=True)
    shutil.copy(LIB, repo / ".claude" / "hooks" / "_lib.sh")
    subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
    stubdir = tmp_path / "AppData" / "Local" / "Microsoft" / "WindowsApps"
    stubdir.mkdir(parents=True)
    marker = tmp_path / "stub_was_run"
    stub = stubdir / "python3"
    stub.write_text(
        f"#!/usr/bin/env bash\ntouch '{marker.as_posix()}'\nsleep {SLOW}\n", encoding="utf-8"
    )
    stub.chmod(0o755)
    (tmp_path / "home").mkdir()
    return repo, stubdir, marker, tmp_path / "home"


def _lookup(repo: Path, stubdir: Path, home: Path) -> tuple[str, float]:
    env = dict(os.environ)
    env["PATH"] = stubdir.as_posix() + os.pathsep + env.get("PATH", "")
    env["HOME"] = home.as_posix()
    env["GIT_CEILING_DIRECTORIES"] = repo.parent.parent.as_posix()
    started = time.time()
    done = subprocess.run(
        [_git_bash(), "-c", "source ./.claude/hooks/_lib.sh; find_divineos_python"],
        cwd=str(repo),
        env=env,
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    return done.stdout.strip(), time.time() - started


def test_with_no_venv_the_stub_is_never_run_and_the_lookup_returns_quickly(scratch) -> None:
    repo, stubdir, marker, home = scratch
    out, elapsed = _lookup(repo, stubdir, home)
    assert not marker.exists(), (
        "the Store stub was EXECUTED: it must be rejected by its path before it is run"
    )
    assert "windowsapps" not in out.lower().replace("\\", "/"), f"returned a Store path: {out}"
    assert elapsed < 25, f"the lookup took {elapsed:.0f}s: something waited unbounded"


def test_the_missing_venv_is_a_counted_fact(scratch) -> None:
    repo, stubdir, _marker, home = scratch
    _lookup(repo, stubdir, home)
    log = home / ".divineos" / "hook-liveness.log"
    assert log.is_file(), "no liveness log was written"
    assert "venv_missing" in log.read_text(encoding="utf-8", errors="replace")


def test_a_real_venv_wins_at_once_and_the_stub_is_not_touched(scratch) -> None:
    repo, stubdir, marker, home = scratch
    venv_python = repo / ".venv" / "bin" / "python"
    venv_python.parent.mkdir(parents=True)
    venv_python.write_text("#!/usr/bin/env bash\nexit 0\n", encoding="utf-8")
    venv_python.chmod(0o755)
    out, elapsed = _lookup(repo, stubdir, home)
    assert out.endswith("/.venv/bin/python"), out
    assert not marker.exists()
    assert elapsed < 10
    log = home / ".divineos" / "hook-liveness.log"
    assert not log.exists() or "venv_missing" not in log.read_text(
        encoding="utf-8", errors="replace"
    )


def test_a_path_python_that_hangs_is_bounded_and_skipped(scratch, tmp_path: Path) -> None:
    """Not under WindowsApps, so it is run: but under a time limit, so a hang cannot hold the hook."""
    repo, _stubdir, _marker, home = scratch
    slow_dir = tmp_path / "slowbin"
    slow_dir.mkdir()
    slow = slow_dir / "python3"
    slow.write_text(f"#!/usr/bin/env bash\nsleep {SLOW}\n", encoding="utf-8")
    slow.chmod(0o755)
    started = time.time()
    env = dict(os.environ)
    env["PATH"] = slow_dir.as_posix() + os.pathsep + env.get("PATH", "")
    env["HOME"] = home.as_posix()
    env["GIT_CEILING_DIRECTORIES"] = repo.parent.parent.as_posix()
    subprocess.run(
        [_git_bash(), "-c", "source ./.claude/hooks/_lib.sh; find_divineos_python"],
        cwd=str(repo),
        env=env,
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    assert time.time() - started < 25, "a hanging python on PATH held the lookup past its limit"


def test_the_resolver_keeps_the_real_venv_first_and_the_function_exists() -> None:
    text = LIB.read_text(encoding="utf-8")
    assert "find_divineos_python()" in text
    assert text.index(".venv/Scripts/python.exe") < text.index("venv_missing")
