"""The post-commit auto-close hook is never killed by the harness, never loses a commit silently, and never loops.

Dad, 2026-11-20, after a hook timed out on screen: "it shouldnt happen at all.. at very least it should have tried again,
otherwise the hook is just gone and what it was trying to do gets past it".

THE THREE REPAIRS, each through the real hook run in a real temporary git checkout, with a stub `divineos` that can answer
at once, answer slowly or fail, and a temporary HOME so the real timing log and state files are never touched:
  * ONE START, ONE END per run. The script sources _lib.sh twice and each source used to write a start, so a finished run
    left a start with no end that read as a hang (57 of 470 runs in the real log, 2026-11-19 to 11-20). The guard is the
    2026-08-24 fix, which sat on a side branch and never reached main.
  * ONE HEAD MEMORY PER CHECKOUT. The memory was one machine-wide file, so two seats with different HEADs each looked like
    a new commit to the other and ran the slow path on every alternation (93 alternations against 19 real commits).
  * A RETRY THAT CANNOT LOOP. The slow step runs under the hook's own limit (below the harness's 10 seconds). A timed-out
    or failed run is NOT recorded as done, so the next call tries again, up to three attempts per HEAD; then it gives up
    LOUDLY (a line in the hook's own log) and records the HEAD so it cannot become a hot loop. The invariant: a HEAD is
    marked done only after a good run or after the third attempt, and the attempts for a HEAD never exceed three.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOKS = REPO / ".claude" / "hooks"
HOOK_NAME = "post-commit-auto-close.sh"


def _bash() -> str | None:
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


BASH = _bash()
pytestmark = pytest.mark.skipif(
    not (HOOKS / HOOK_NAME).exists() or BASH is None or shutil.which("git") is None,
    reason="hook, git or a POSIX bash absent here -- could-not-look, which is not a pass",
)

LIMIT_S = 2  # the hook's own limit, shortened for the test through the same environment variable the real hook reads
_GIT_ENV = {
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@t",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@t",
}


@pytest.fixture()
def world(tmp_path):
    home = tmp_path / "home"
    (home / ".divineos").mkdir(parents=True)
    bindir = tmp_path / "bin"
    bindir.mkdir()
    stub = bindir / "divineos"
    stub.write_text(
        '#!/bin/bash\necho "$PWD $*" >> "$STUB_CALLS"\n'
        'case "$STUB_MODE" in\n  slow) sleep 30 ;;\n  fail) exit 1 ;;\nesac\nexit 0\n',
        encoding="utf-8",
    )
    stub.chmod(0o755)
    return {"home": home, "bin": bindir, "calls": tmp_path / "calls.log", "tmp": tmp_path}


def _checkout(world, name: str) -> Path:
    root = world["tmp"] / name
    (root / ".claude" / "hooks").mkdir(parents=True)
    for f in ("_lib.sh", HOOK_NAME):
        shutil.copy(HOOKS / f, root / ".claude" / "hooks" / f)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    _commit(root, "first")
    return root


def _commit(root: Path, message: str) -> None:
    subprocess.run(
        ["git", "commit", "-q", "--allow-empty", "-m", message],
        cwd=root,
        check=True,
        env={**os.environ, **_GIT_ENV},
    )


def _run(world, root: Path, mode: str = "ok") -> float:
    env = {
        **os.environ,
        "HOME": str(world["home"]),
        "USERPROFILE": str(world["home"]),
        "PATH": str(world["bin"]) + os.pathsep + os.environ.get("PATH", ""),
        "STUB_MODE": mode,
        "STUB_CALLS": str(world["calls"]),
        "AUTO_CLOSE_SELF_TIMEOUT_S": str(LIMIT_S),
        "DIVINEOS_PYTHON": sys.executable,
    }
    env.pop("DIVINEOS_HOME", None)
    start = time.time()
    subprocess.run(
        [BASH, (root / ".claude" / "hooks" / HOOK_NAME).as_posix()],
        cwd=root,
        env=env,
        capture_output=True,
        timeout=60,
    )
    return time.time() - start


def _calls(world) -> int:
    path = world["calls"]
    return len(path.read_text(encoding="utf-8").splitlines()) if path.exists() else 0


def _hook_log(world) -> str:
    log = world["home"] / ".divineos" / "post_commit_auto_close.log"
    return log.read_text(encoding="utf-8") if log.exists() else ""


def _timing_rows(world) -> list[dict]:
    path = world["home"] / ".divineos" / "hook_timing.jsonl"
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if HOOK_NAME in line
    ]


def test_a_run_that_does_the_slow_work_writes_one_start_and_one_end(world) -> None:
    root = _checkout(world, "a")
    _run(world, root)
    assert _calls(world) == 1  # control: the slow path really ran
    phases = [r["phase"] for r in _timing_rows(world)]
    assert phases.count("start") == 1 and phases.count("end") == 1, phases


def test_the_same_head_runs_the_slow_work_only_once(world) -> None:
    root = _checkout(world, "a")
    for _ in range(3):
        _run(world, root)
    assert _calls(world) == 1


def test_two_checkouts_with_different_heads_do_not_trigger_each_other(world) -> None:
    a, b = _checkout(world, "a"), _checkout(world, "b")
    _commit(b, "second, so the two heads differ")
    for _ in range(3):
        _run(world, a)
        _run(world, b)
    assert _calls(world) == 2  # once per checkout, not on every alternation


def test_a_new_commit_runs_the_slow_work_again(world) -> None:
    root = _checkout(world, "a")
    _run(world, root)
    _commit(root, "another")
    _run(world, root)
    assert _calls(world) == 2


def test_a_slow_step_ends_inside_the_limit_and_is_tried_again_on_the_next_call(world) -> None:
    root = _checkout(world, "a")
    elapsed = _run(world, root, mode="slow")
    assert elapsed < 8, (
        elapsed
    )  # the hook finished by its own clock, well inside the harness's 10 seconds
    assert "timed out" in _hook_log(world)
    _run(
        world, root, mode="ok"
    )  # the retry: the same HEAD was NOT recorded, so it runs again and now succeeds
    assert _calls(world) == 2
    _run(world, root, mode="ok")
    assert _calls(world) == 2  # and now it is recorded: no third call


def test_it_gives_up_loudly_after_three_attempts_and_never_loops(world) -> None:
    root = _checkout(world, "a")
    for _ in range(6):
        _run(world, root, mode="slow")
    assert _calls(world) == 3  # three attempts, never a fourth
    assert "gave up" in _hook_log(world)


def test_a_failing_step_is_retried_and_capped_the_same_way(world) -> None:
    root = _checkout(world, "a")
    for _ in range(5):
        _run(world, root, mode="fail")
    assert _calls(world) == 3
    assert "gave up" in _hook_log(world)


def test_a_new_head_gets_a_fresh_three_attempts(world) -> None:
    root = _checkout(world, "a")
    for _ in range(4):
        _run(world, root, mode="fail")
    assert _calls(world) == 3
    _commit(root, "another")
    _run(world, root, mode="ok")
    assert _calls(world) == 4


def test_a_repo_with_no_commit_does_nothing(world) -> None:
    root = world["tmp"] / "empty"
    (root / ".claude" / "hooks").mkdir(parents=True)
    for f in ("_lib.sh", HOOK_NAME):
        shutil.copy(HOOKS / f, root / ".claude" / "hooks" / f)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    _run(world, root)
    assert _calls(world) == 0
