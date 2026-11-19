"""The pre-commit script must run its checks with THIS checkout's interpreter, and still stop honestly when there is none.

THE FAILURE, 2026-11-19. The script runs every check through bare ``python``. On this machine
bare ``python`` is the global install, which points at a sibling checkout, so the script's own
first check (verify-import) correctly STOPPED with "the interpreter does not load this
repository". The stop was honest, but the repair was left to me: put the venv first on PATH by
hand. The wrapper's own header says why: ``python -m divineos`` and bare ``python`` bypass the
sealed environment, and only the ``divineos`` command goes through it.

WHAT IS PINNED, each in a throwaway git repo with a copy of the real script:

  * with a venv present, the script's first python call goes to THAT venv's interpreter (a fake
    one that prints a marker proves which was called, so this is not a happy path made agreeable);
  * with no venv anywhere, it does not invent one: it falls through to whatever ``python`` is, and
    the existing verify-import stop is what speaks.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
from pathlib import Path

import pytest

REAL_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "precommit.sh"
BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(BASH is None, reason="needs bash")

MARKER = "FAKE-VENV-PYTHON-WAS-CALLED"


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy(REAL_SCRIPT, repo / "scripts" / "precommit.sh")
    _git(repo, "init", "-q")
    return repo


def _fake_python(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'#!/bin/bash\necho {MARKER} "$@"\nexit 0\n', encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _run(repo: Path) -> str:
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    done = subprocess.run(
        [BASH, "scripts/precommit.sh"],
        cwd=repo,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    return done.stdout + done.stderr


def test_it_calls_the_checkouts_own_venv_python_first(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    _fake_python(repo / ".venv" / "bin" / "python")
    _fake_python(repo / ".venv" / "Scripts" / "python.exe")
    out = _run(repo)
    assert MARKER in out
    assert "-m divineos doctor verify-import" in out


def test_with_no_venv_anywhere_it_does_not_invent_one(tmp_path: Path) -> None:
    repo = _repo(tmp_path)
    out = _run(repo)
    assert MARKER not in out
