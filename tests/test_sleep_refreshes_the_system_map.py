"""The System Map's recount had no caller: it ran when someone remembered, and the page went a day stale.
Sleep already runs at every compaction, so the recount is a phase of it. These tests pin that it is
registered (the plug-in), that it runs the real script that exists in this tree, and that a script that
fails, hangs or is missing is RECORDED in the report and never crashes the rest of sleep.
"""

import sys
from pathlib import Path

from divineos.core import sleep
from divineos.core.sleep import DreamReport

ROOT = Path(__file__).resolve().parent.parent


def _script(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "fake_recount.py"
    p.write_text(body, encoding="utf-8")
    return p


def test_the_map_recount_is_one_of_sleeps_phases() -> None:
    assert "map_recount" in [name for name, _ in sleep._PHASES]


def test_the_phase_points_at_the_real_script_in_this_tree() -> None:
    assert sleep.MAP_RECOUNT_SCRIPT == ROOT / "scripts" / "recount_system_map.py"
    assert sleep.MAP_RECOUNT_SCRIPT.exists()


def test_a_script_that_succeeds_is_recorded_with_its_last_line(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        sleep, "MAP_RECOUNT_SCRIPT", _script(tmp_path, "print('recounted today: 3 modules')")
    )
    report = DreamReport(started_at=0.0)
    sleep._phase_map_recount(report)
    assert report.map_recount_result["ok"] is True
    assert report.map_recount_result["last_line"] == "recounted today: 3 modules"


def test_a_script_that_fails_is_recorded_and_does_not_raise(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        sleep, "MAP_RECOUNT_SCRIPT", _script(tmp_path, "import sys; print('boom'); sys.exit(3)")
    )
    report = DreamReport(started_at=0.0)
    sleep._phase_map_recount(report)
    assert report.map_recount_result["ok"] is False
    assert report.map_recount_result["returncode"] == 3
    assert report.map_recount_result["last_line"] == "boom"


def test_a_script_that_hangs_is_cut_off_and_recorded(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        sleep, "MAP_RECOUNT_SCRIPT", _script(tmp_path, "import time; time.sleep(30)")
    )
    monkeypatch.setattr(sleep, "MAP_RECOUNT_TIMEOUT", 1)
    report = DreamReport(started_at=0.0)
    sleep._phase_map_recount(report)
    assert report.map_recount_result["ok"] is False
    assert report.map_recount_result["timed_out"] is True


def test_a_missing_script_is_recorded_as_missing_not_as_success(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(sleep, "MAP_RECOUNT_SCRIPT", tmp_path / "does_not_exist.py")
    report = DreamReport(started_at=0.0)
    sleep._phase_map_recount(report)
    assert report.map_recount_result["ok"] is False
    assert report.map_recount_result["missing"] is True


def test_skipping_upkeep_leaves_the_real_recount_alone(tmp_path, monkeypatch) -> None:
    """Sleep's own tests call run_sleep(skip_maintenance=True); the recount asks GitHub and must not run there."""
    ran = tmp_path / "ran.txt"
    monkeypatch.setattr(
        sleep, "MAP_RECOUNT_SCRIPT", _script(tmp_path, f"open({str(ran)!r}, 'w').write('x')")
    )
    monkeypatch.setattr(sleep, "_PHASES", [("map_recount", sleep._phase_map_recount)])
    report = sleep.run_sleep(skip_maintenance=True, _in_process_only=True)
    assert not ran.exists()
    assert report.map_recount_result == {}
    report = sleep.run_sleep(skip_maintenance=False, _in_process_only=True)
    assert ran.exists()
    assert report.map_recount_result["ok"] is True


def test_the_phase_runs_with_the_same_python_that_runs_sleep(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        sleep, "MAP_RECOUNT_SCRIPT", _script(tmp_path, "import sys; print(sys.executable)")
    )
    report = DreamReport(started_at=0.0)
    sleep._phase_map_recount(report)
    assert report.map_recount_result["last_line"] == sys.executable
