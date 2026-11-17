"""`divineos auto-cycle fire` must say it is the mechanical step, and what the ritual still owes.

Dad, 2026-11-16: "what you ran was not the full ritual.. where was the compass
reflection? the dream? the rest? all of which should have come before those 3."
I had run `fire` while the ritual stood at WALK and called it the ritual. Its own
output (steps, "handshake marker written") reads like completion and says
nothing about the stage.

This is a presentation aid and the walk (Watts) said so: it is something I must
read and heed, which is not the structural guarantee. The structural half is in
test_the_closing_save_runs_after_the_rest.py. This pins only that the words are
there, true to the state file, and honest when they cannot be.

Real state files in a temp folder; the CLI is run for real with --dry-run so no
cycle executes. Nothing mocks the code under test.
"""

from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

import pytest
from click.testing import CliRunner

from divineos.cli.auto_cycle_commands import auto_cycle_group
from divineos.core import auto_cycle


def _seed(
    state_dir: Path, stage: str, name: str = "ritual_aaaaaaaaaaaa.json", age: float = 0
) -> Path:
    path = state_dir / name
    path.write_text(json.dumps({"stage": stage, "started_at": 1.0}), encoding="utf-8")
    if age:
        past = time.time() - age
        os.utime(path, (past, past))
    return path


@pytest.mark.parametrize(
    ("stage", "owed_word"),
    [
        ("WALK", "walk"),
        ("DREAM", "dream"),
        ("FILE", "drawer"),
        ("REST", "rest"),
    ],
)
def test_each_open_stage_names_what_is_still_owed_before_this_save(
    stage: str, owed_word: str
) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), stage)
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert f"stage {stage}" in line, line
    assert owed_word in line.lower(), f"the line does not name what is owed: {line!r}"
    assert "still owed" in line, line


def test_the_closing_stage_says_the_save_is_the_last_step() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "MECH")
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "stage MECH" in line
    assert "still owed" not in line, f"the closing stage claimed work was owed: {line!r}"


def test_a_finished_ritual_does_not_claim_anything_is_owed() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "DONE")
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "stage DONE" in line
    assert "still owed" not in line, line


def test_the_newest_state_file_is_the_one_read() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "DONE", name="ritual_old000000000.json", age=7200)
        _seed(Path(tmp), "DREAM", name="ritual_new000000000.json")
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "stage DREAM" in line, line


def test_the_line_admits_it_cannot_tell_which_session_the_file_is_from() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "WALK")
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "cannot tell which session" in line, line


def test_no_state_file_says_it_could_not_look_and_never_says_nothing_is_owed() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "could not read" in line, line
    assert "stage DONE" not in line and "nothing" not in line.lower(), line


def test_an_old_state_file_shows_its_age_in_days_not_a_huge_minute_count() -> None:
    """Today's finished state is cleared by the re-arm, so the newest left can be days old."""
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "DREAM", age=8 * 86400)
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "8 days ago" in line, line


def test_an_unparseable_state_file_says_it_could_not_look() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "ritual_bad000000000.json").write_text("{not json", encoding="utf-8")
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "could not read" in line, line
    assert "nothing" not in line.lower(), line


def test_an_unknown_stage_is_not_read_as_finished() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "SOMETHING_NEW")
        line = auto_cycle.ritual_stage_line(Path(tmp))
    assert "could not read" in line, f"an unknown stage was reported as if known: {line!r}"


def test_the_real_command_prints_the_mechanical_only_line_and_the_stage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        _seed(Path(tmp), "WALK")
        monkeypatch.setenv("AUTO_CYCLE_STATE_DIR", tmp)
        result = CliRunner().invoke(auto_cycle_group, ["fire", "--force", "--dry-run"])
    assert result.exit_code == 0, result.output
    out = result.output
    assert "mechanical step only" in out, f"fire did not name itself: {out!r}"
    assert "stage WALK" in out, f"fire did not show the ritual stage: {out!r}"
    assert out.rstrip().splitlines()[-1].startswith("[auto-cycle]"), out
