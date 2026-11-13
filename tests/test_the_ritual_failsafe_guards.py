"""Three guards on the ritual's failsafe, each paired with the case that shows it is not hollow.

Dad, 2026-11-13: the ritual held my writing hand for two hours. The failsafe relabelled the
stage, so "the file that ends the stage is never blocked" stopped recognising the dream; it also
re-launched the mechanical sweep on every tool call, and stored the launch time as a yes/no.
Each test runs the real hook against a seeded state file. Aria's standing ask: a guard that would
still pass when hollowed out is no guard, so every pass here has a refusal beside it.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "auto-cycle-token-trigger.sh"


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
    not HOOK.exists() or BASH is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)

PAST_THE_WALL = 990_000
STARTED = (
    time.time() + 10_000
)  # started in the future: no real file in this repo can count as evidence yet


def _run(
    tmp_path: Path,
    event: str,
    tool_input: dict | None = None,
    stage: str = "DREAM",
    doorman_done: bool = True,
):
    transcript = tmp_path / "session.jsonl"
    row = {"type": "assistant", "message": {"usage": {"input_tokens": PAST_THE_WALL}}}
    transcript.write_text(json.dumps(row) + "\n", encoding="utf-8")
    key = hashlib.sha1(str(transcript).encode()).hexdigest()[:12]
    state_file = tmp_path / f"ritual_{key}.json"
    if not state_file.exists():
        state_file.write_text(
            json.dumps(
                {
                    "started_at": STARTED,
                    "stage": stage,
                    "order": "dream_rest_mech",
                    "doorman_done": doorman_done,
                    "defers_used": 3,
                }
            ),
            encoding="utf-8",
        )
    shim_dir = tmp_path / "shim"
    shim_dir.mkdir(exist_ok=True)
    shim = shim_dir / "divineos"
    shim.write_text('#!/bin/sh\necho "SHIM divineos $*"\n', encoding="utf-8", newline="\n")
    subprocess.run([BASH, "-c", f"chmod 755 '{shim.as_posix()}'"], check=True)
    real_path = next((v for k, v in os.environ.items() if k.upper() == "PATH"), "")
    env = {k: v for k, v in os.environ.items() if k.upper() != "PATH"}
    env.update(
        {
            "PATH": str(shim_dir) + os.pathsep + real_path,
            "HOME": str(tmp_path / "home"),
            "AUTO_CYCLE_STATE_DIR": str(tmp_path),
            "AUTO_CYCLE_HOOK_EVENT": event,
            "DIVINEOS_PYTHON": sys.executable,
        }
    )
    env.pop("AUTO_CYCLE_RITUAL_UNBLOCK", None)
    who = subprocess.run(
        [BASH, "-c", "command -v divineos"], capture_output=True, env=env, timeout=30
    ).stdout.decode()
    assert "shim" in who, f"the stand-in divineos is not first on PATH ({who!r}); refusing to run"
    payload = {"transcript_path": str(transcript)}
    if tool_input is not None:
        payload.update({"tool_name": "Write", "tool_input": tool_input})
    done = subprocess.run(
        [BASH, str(HOOK)],
        input=json.dumps(payload).encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=180,
    )
    return done, state_file


# ---- guard 1: the stage's own artifact passes even after the failsafe relabels the stage ------


def test_the_dream_is_allowed_through_the_failsafe_wall(tmp_path):
    done, _ = _run(tmp_path, "PreToolUse", {"file_path": "C:/work/dreams/aether/a-dream.md"})
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")


def test_an_ordinary_write_at_the_same_wall_is_still_refused(tmp_path):
    done, _ = _run(tmp_path, "PreToolUse", {"file_path": "C:/work/src/some_module.py"})
    assert done.returncode == 2


@pytest.mark.parametrize(
    "path",
    [
        "C:/work/src/dreams_helper.py",  # the word is only part of a file name
        "C:/work/src/dreams/evil.py",  # a folder that shares the name, holding code
        "C:/work/dreams/aether/run.sh",  # right folder, not a prose file
        "C:/work/dreams",  # the folder itself
    ],
)
def test_a_path_that_only_resembles_a_dream_is_still_refused(tmp_path, path):
    done, _ = _run(tmp_path, "PreToolUse", {"file_path": path})
    assert done.returncode == 2


# ---- guard 2: no second sweep while the first is alive ---------------------------------------


def _live_pid() -> tuple[subprocess.Popen, str]:
    """A process the hook's own bash can signal, so `kill -0` sees what it would see for a sweep."""
    proc = subprocess.Popen(
        [BASH, "-c", "sleep 120 & echo $!; wait"], stdout=subprocess.PIPE, text=True
    )
    assert proc.stdout is not None
    pid = proc.stdout.readline().strip()
    assert pid.isdigit(), "the control process did not start, so the guard cannot be tested yet"
    return proc, pid


def test_a_live_sweep_is_not_launched_over(tmp_path):
    proc, pid = _live_pid()
    try:
        (tmp_path / "auto_cycle_mech.pid").write_text(pid, encoding="utf-8")
        done, _ = _run(tmp_path, "UserPromptSubmit")
        out = done.stdout.decode("utf-8", "replace")
        assert "still running" in out
        assert "launched in background" not in out
    finally:
        proc.kill()


def test_a_stale_pid_file_whose_number_is_alive_does_not_block_a_launch(tmp_path):
    """The number has been reused by something unrelated: an old file must not read as a sweep."""
    proc, pid = _live_pid()
    try:
        pidfile = tmp_path / "auto_cycle_mech.pid"
        pidfile.write_text(pid, encoding="utf-8")
        old = time.time() - 8 * 3600
        os.utime(pidfile, (old, old))
        done, _ = _run(tmp_path, "UserPromptSubmit")
        out = done.stdout.decode("utf-8", "replace")
        assert "launched in background" in out
    finally:
        proc.kill()


def test_a_finished_sweep_removes_its_own_pid_file(tmp_path):
    done, _ = _run(tmp_path, "UserPromptSubmit")
    assert "launched in background" in done.stdout.decode("utf-8", "replace")
    pidfile = tmp_path / "auto_cycle_mech.pid"
    for _ in range(50):  # the stand-in sweep ends at once; give the detached shell a moment
        if not pidfile.exists():
            break
        time.sleep(0.2)
    assert not pidfile.exists()


def test_with_no_live_sweep_one_is_launched(tmp_path):
    (tmp_path / "auto_cycle_mech.pid").write_text("99999999", encoding="utf-8")
    done, _ = _run(tmp_path, "UserPromptSubmit")
    out = done.stdout.decode("utf-8", "replace")
    assert "launched in background" in out
    assert "still running" not in out


# ---- guard 3: the launch time stays a time ---------------------------------------------------


def test_the_launch_time_is_stored_as_a_number_not_a_flag(tmp_path):
    _, state_file = _run(tmp_path, "UserPromptSubmit")
    launched = json.loads(state_file.read_text(encoding="utf-8")).get("mech_launched_at")
    assert isinstance(launched, int) and not isinstance(launched, bool)
    assert launched > 1_700_000_000


def test_a_plain_flag_is_still_a_flag(tmp_path):
    """The seed says doorman_done is False, so only the hook's own setter can make it True here."""
    _, state_file = _run(tmp_path, "UserPromptSubmit", doorman_done=False)
    state = json.loads(state_file.read_text(encoding="utf-8"))
    assert state.get("doorman_done") is True  # a real bool, not 1 and not a timestamp
