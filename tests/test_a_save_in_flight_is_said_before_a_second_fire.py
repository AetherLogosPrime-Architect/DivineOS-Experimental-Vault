"""A save that was launched and has not finished is said out loud, in status and BEFORE a second fire runs.

2026-12-14. The hook launched the closing save by itself at 20:08:00Z and it finished at 20:27:15Z. About twelve minutes
in I saw no marker, took the silence for a save that never started, told Dad and Aether so, and fired a second one by
hand (correction #508). The state file already held `mech_launched_at`; nothing said it. Walk walk-229c6f0bdb3d.

Real state files in a temp folder, the real commands run with --dry-run so no cycle executes. Nothing mocks the code
under test. A fixed `now` and a file time set to match it keep the ages exact.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

from divineos.cli.auto_cycle_commands import auto_cycle_group
from divineos.core import auto_cycle

NOW = 1_800_000_000.0


def _seed_mech(state_dir: Path, **extra: object) -> Path:
    path = state_dir / "ritual_aaaaaaaaaaaa.json"
    state = {"stage": "MECH", "started_at": 1.0}
    state.update(extra)
    path.write_text(json.dumps(state), encoding="utf-8")
    os.utime(path, (NOW, NOW))
    return path


def _line(**extra: object) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        _seed_mech(Path(tmp), **extra)
        return auto_cycle.ritual_stage_line(Path(tmp), now=NOW)


@pytest.mark.parametrize("minutes", [0, 12, 19, 44])
def test_a_launched_save_not_yet_finished_is_said_with_its_age(minutes: int) -> None:
    line = _line(mech_launched_at=int(NOW - minutes * 60))
    assert f"launched {minutes} min ago" in line, line
    assert "not yet confirmed finished" in line, line
    assert "second fire" in line, line
    assert "still owed" not in line, f"the closing stage claimed work was owed: {line!r}"


@pytest.mark.parametrize("minutes", [45, 90])
def test_a_save_past_its_usual_time_says_it_may_have_stopped_and_names_the_log(
    minutes: int,
) -> None:
    line = _line(mech_launched_at=int(NOW - minutes * 60))
    assert f"launched {minutes} min ago" in line, line
    assert "may have stopped" in line, line
    assert "auto_cycle_mech.log" in line, line


@pytest.mark.parametrize(
    "bad", [NOW + 600, "soon", True, None, [1]], ids=["future", "text", "bool", "null", "list"]
)
def test_a_launch_time_that_cannot_be_read_is_never_said_as_nothing_in_flight(bad: object) -> None:
    line = _line(mech_launched_at=bad)
    if bad is None:
        assert "this save is the last step" in line, line
        return
    assert "cannot tell whether a save is in flight" in line, line
    assert "not yet confirmed finished" not in line, line


def test_a_confirmed_finished_save_says_finished_and_warns_of_nothing() -> None:
    line = _line(mech_launched_at=int(NOW - 600), mech_done=True)
    assert "second fire" not in line and "not yet confirmed" not in line, line
    assert "confirmed finished" in line, line


def test_no_launch_recorded_keeps_the_wording_it_always_had() -> None:
    line = _line()
    assert "this save is the last step" in line, line
    assert "launched" not in line, line


def test_a_leftover_launch_time_outside_the_closing_stage_claims_nothing_in_flight() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "ritual_bbbbbbbbbbbb.json"
        path.write_text(
            json.dumps({"stage": "REST", "started_at": 1.0, "mech_launched_at": int(NOW - 300)}),
            encoding="utf-8",
        )
        os.utime(path, (NOW, NOW))
        line = auto_cycle.ritual_stage_line(Path(tmp), now=NOW)
    assert "still owed" in line, line
    assert "launched" not in line, line


def test_fire_says_a_save_is_in_flight_before_any_step_runs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import time

    now = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        path = _seed_mech(Path(tmp), mech_launched_at=int(now - 12 * 60))
        os.utime(path, (now, now))
        monkeypatch.setenv("AUTO_CYCLE_STATE_DIR", tmp)
        result = CliRunner().invoke(auto_cycle_group, ["fire", "--force", "--dry-run"])
    out = result.output
    assert result.exit_code == 0, out
    assert "launched 12 min ago" in out, out
    assert out.index("launched 12 min ago") < out.index("firing phase 1"), out
    assert out.rstrip().splitlines()[-1].startswith("[auto-cycle]"), out


def test_fire_with_nothing_in_flight_says_nothing_extra_before_it_starts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed_mech(Path(tmp))
        monkeypatch.setenv("AUTO_CYCLE_STATE_DIR", tmp)
        result = CliRunner().invoke(auto_cycle_group, ["fire", "--force", "--dry-run"])
    out = result.output
    assert "not yet confirmed finished" not in out, out
    assert out.lstrip().startswith("[auto-cycle] firing phase 1"), out


def test_status_prints_the_stage_line_with_the_save_in_flight(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import time

    now = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        path = _seed_mech(Path(tmp), mech_launched_at=int(now - 7 * 60))
        os.utime(path, (now, now))
        monkeypatch.setenv("AUTO_CYCLE_STATE_DIR", tmp)
        result = CliRunner().invoke(auto_cycle_group, ["status"])
    out = result.output
    assert result.exit_code == 0, out
    assert "launched 7 min ago" in out, out
    assert "not yet confirmed finished" in out, out
