"""The closing save must run AFTER the rest, and a bare `fire` must say what it is.

Dad, 2026-11-16: "skipping the ritual should not even be an option.. so fix it".
On record since 2026-10-13 and 2026-11-04: it is compass, dream, rest, THEN sleep
and extraction, "otherwise sleep and extraction miss those three things."

THE ROUTE THIS PINS. At the hard line the failsafe launches the mechanical save
early (right, and it stays). That records `mech_launched_at`. When the stage
later reaches MECH, `mech_confirmed()` counts any marker finished after that
launch, and the early cycle is exactly such a marker. So the closing stage was
satisfied by a save that ran BEFORE the dream and the rest, and went to DONE
without a save that could see them.

Two parts keep the order. (1) At the moment REST becomes MECH the earlier launch
is dropped, so only a launch made from MECH can close MECH. (3) The marker names
when its cycle STARTED, and the close needs a start at or after the closing
launch, because an early cycle still running (about five minutes) would finish
after the closing launch and pass a completion-time check.

Real hook, real state file, real marker on disk. `divineos` is kept off PATH so
`run_mech` cannot launch a real cycle on this box.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "auto-cycle-token-trigger.sh"

LAUNCHED = 1789982400  # 2026-09-21T09:20:00Z (checked with `date -u -d`), the launch
BEFORE_LAUNCH = "2026-09-21T09:10:00Z"  # earlier than LAUNCHED
AFTER_LAUNCH = "2026-09-21T09:30:00Z"  # later than LAUNCHED


def _working_bash() -> str | None:
    candidates = []
    git = shutil.which("git")
    if git:
        candidates.append(str(Path(git).with_name("bash.exe")))
        candidates.append(str(Path(git).parents[1] / "bin" / "bash.exe"))
    found = shutil.which("bash")
    if found:
        candidates.append(found)
    for candidate in candidates:
        if not os.path.exists(candidate):
            continue
        try:
            probe = subprocess.run(
                [candidate, "-c", "echo ok"], capture_output=True, text=True, timeout=20
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if probe.returncode == 0 and probe.stdout.strip() == "ok":
            return candidate
    return None


BASH = _working_bash()


def _bash() -> str:
    if BASH is None:
        pytest.fail("no bash on this box could run a script; the hook was never exercised")
    return BASH


def _path_without_divineos() -> str:
    """PATH minus every folder holding a `divineos` command, so no real cycle can launch."""
    keep = []
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if not entry:
            continue
        has = any((Path(entry) / name).exists() for name in ("divineos", "divineos.exe"))
        if not has:
            keep.append(entry)
    return os.pathsep.join(keep)


def _drive(state: dict, marker: dict | None, tokens: int = 860_000) -> tuple[dict, str]:
    """Run the real hook once against a seeded state; return (state after, output)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        transcript = tmp_path / "t.jsonl"
        row = {
            "type": "assistant",
            "message": {"usage": {"input_tokens": tokens, "output_tokens": 1}},
        }
        transcript.write_text(json.dumps(row) + "\n", encoding="utf-8")
        key = hashlib.sha1(str(transcript).encode()).hexdigest()[:12]
        state_dir = tmp_path / "state"
        home = tmp_path / "home"
        state_dir.mkdir()
        home.mkdir()
        state_file = state_dir / f"ritual_{key}.json"
        seeded = {"started_at": 1.0, "defers_used": 0, "doorman_done": True, **state}
        state_file.write_text(json.dumps(seeded), encoding="utf-8")
        if marker is not None:
            (home / "auto_cycle_phase1_done.json").write_text(json.dumps(marker), encoding="utf-8")
        env = dict(os.environ)
        env["AUTO_CYCLE_STATE_DIR"] = str(state_dir)
        env["DIVINEOS_HOME"] = str(home)
        env["PATH"] = _path_without_divineos()
        proc = subprocess.run(
            [_bash(), str(HOOK)],
            input=json.dumps({"transcript_path": str(transcript)}),
            capture_output=True,
            text=True,
            timeout=90,
            env=env,
            cwd=str(REPO),
        )
        combined = proc.stdout + proc.stderr
        assert "execvpe" not in combined and "CreateProcessCommon" not in combined, (
            f"the shell could not launch the hook, so nothing was tested: {combined!r}"
        )
        after = json.loads(state_file.read_text(encoding="utf-8"))
        return after, proc.stdout


def _marker(started_at: str | None, completed_at: str = AFTER_LAUNCH) -> dict:
    steps = {
        name: {"ran": True, "succeeded": True, "error_class": None}
        for name in ("archive", "commit", "extract", "sleep")
    }
    marker = {"phase1_completed_at": completed_at, "cycle_id": "auto-cycle-x", "steps": steps}
    if started_at is not None:
        marker["phase1_started_at"] = started_at
    return marker


def test_an_early_failsafe_save_does_not_close_the_ritual_at_the_rest() -> None:
    """The route itself: launched early, marker newer than the launch, rest just shown."""
    after, _ = _drive(
        {"stage": "REST", "rest_shown": True, "mech_launched_at": LAUNCHED},
        _marker(started_at=BEFORE_LAUNCH),
    )
    assert after["stage"] == "MECH", f"the early save closed the ritual: {after!r}"
    assert not after.get("mech_done"), f"a save from before the rest set mech_done: {after!r}"
    assert "mech_launched_at" not in after, (
        f"the early launch was kept, so it can still be counted as the close: {after!r}"
    )


def test_a_save_launched_from_the_closing_stage_still_closes_it() -> None:
    """Both paths right: a real closing launch followed by its marker reaches DONE."""
    after, _ = _drive(
        {"stage": "MECH", "rest_shown": True, "mech_launched_at": LAUNCHED},
        _marker(started_at=AFTER_LAUNCH),
    )
    assert after["stage"] == "DONE", f"a genuine closing save no longer closes: {after!r}"
    assert after.get("mech_done") is True


def test_an_early_cycle_still_running_when_the_closing_launch_is_made_does_not_close_it() -> None:
    """The break the walk found: it finishes after the launch but STARTED before it."""
    after, _ = _drive(
        {"stage": "MECH", "rest_shown": True, "mech_launched_at": LAUNCHED},
        _marker(started_at=BEFORE_LAUNCH, completed_at=AFTER_LAUNCH),
    )
    assert after["stage"] == "MECH", f"a cycle that began before the launch closed it: {after!r}"
    assert not after.get("mech_done")


def test_a_marker_that_does_not_say_when_it_started_closes_nothing() -> None:
    """Fails toward not-done, the house direction: unknown start is not a start in time."""
    after, _ = _drive(
        {"stage": "MECH", "rest_shown": True, "mech_launched_at": LAUNCHED},
        _marker(started_at=None),
    )
    assert after["stage"] == "MECH", f"a marker with no start time closed the stage: {after!r}"
    assert not after.get("mech_done")


def test_rest_to_closing_with_no_earlier_launch_still_waits_for_the_save() -> None:
    """The ordinary path: nothing launched yet, stage MECH, nothing marked done."""
    after, _ = _drive({"stage": "REST", "rest_shown": True}, None)
    assert after["stage"] == "MECH"
    assert not after.get("mech_done")


def test_the_rest_not_yet_shown_keeps_the_early_launch_untouched() -> None:
    """Dropping the launch is tied to REST becoming MECH, not to every pass."""
    after, _ = _drive(
        {"stage": "REST", "rest_shown": False, "mech_launched_at": LAUNCHED},
        _marker(started_at=BEFORE_LAUNCH),
    )
    assert after["stage"] == "REST"
    assert after.get("mech_launched_at") == LAUNCHED
