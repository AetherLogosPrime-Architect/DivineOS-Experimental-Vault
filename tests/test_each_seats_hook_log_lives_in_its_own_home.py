"""Each seat's hook log lives in its own home, and a surface the final packing cuts leaves a row.

2026-12-14. `fires_log_path()` read `DIVINEOS_HOME` and otherwise a literal `~/.divineos`, never `divineos_home()`, so
both seats wrote one file in one home (measured on disk: one `hook_fires.jsonl`, 23 MB, none under either seat's own
home; Aria's own checkout resolves `divineos_home()` to `.divineos-aria`). And the log recorded what each surface did
BEFORE the packing, so a surface the packing then dropped stayed `spoke` (Aether's three prompt-lane runs and Aria's
all read `spoke` for a word that never arrived). Draft: each_seats_hook_log_lives_in_its_own_home_draft_2026-12-04.md,
dated section of 2026-12-14. Walk walk-3c690b0c47bb.

NOT CLAIMED: that a real cut will ever appear (the count answers that, and nothing reads the cut rows yet: written, not
built, until a count surface reads them), that the prompt lane's drawer filing is seen here (the table hook files it, a
separate door), or that the two seats now write separate files until the draft's falsifier has run on both. The
guarantee is per HOME: two checkouts that resolve to one marker still share one file.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import hook_router as hr
from divineos.core import root_cause_before_fix as rcbf
from divineos.core.hook_router import SurfaceOutcome


@pytest.fixture(autouse=True)
def _clean(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "fires.jsonl"))
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))
    hr.clear()
    yield
    hr.clear()


def _rows(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _as_seat(monkeypatch, home):
    """Resolve the way a checkout with its own marker does: no override, no env, divineos_home() says where."""
    monkeypatch.delenv("DIVINEOS_HOOK_FIRES_LOG", raising=False)
    monkeypatch.delenv("DIVINEOS_HOME", raising=False)
    monkeypatch.setattr("divineos.core.paths.divineos_home", lambda: home)


def _surface(name, size):
    return lambda payload: SurfaceOutcome(name=name, output=name[0] * size, state="spoke")


def test_the_log_lives_under_the_seats_own_home(tmp_path, monkeypatch):
    _as_seat(monkeypatch, tmp_path / "seat_a")
    assert hr.fires_log_path() == tmp_path / "seat_a" / "hook_fires.jsonl"


def test_two_seats_get_two_files_and_a_row_in_one_is_not_in_the_other(tmp_path, monkeypatch):
    _as_seat(monkeypatch, tmp_path / "seat_a")
    hr._record_fires("Stop", [("only_in_a", "spoke")])
    _as_seat(monkeypatch, tmp_path / "seat_b")
    hr._record_fires("Stop", [("only_in_b", "spoke")])
    a = [r["surface"] for r in _rows(tmp_path / "seat_a" / "hook_fires.jsonl")]
    b = [r["surface"] for r in _rows(tmp_path / "seat_b" / "hook_fires.jsonl")]
    assert a == ["only_in_a"] and b == ["only_in_b"]


def test_the_test_override_still_wins(tmp_path, monkeypatch):
    """Control: the override the other tests use is untouched, so they keep their own file."""
    monkeypatch.setattr("divineos.core.paths.divineos_home", lambda: tmp_path / "seat_a")
    assert hr.fires_log_path() == tmp_path / "fires.jsonl"


def test_the_door_that_writes_beside_the_router_follows_the_same_home(tmp_path, monkeypatch):
    """root_cause_before_fix wrote its refusal rows into 'the router's one log' by rebuilding the path by hand."""
    _as_seat(monkeypatch, tmp_path / "seat_a")
    assert rcbf._fires_log() == hr.fires_log_path() == tmp_path / "seat_a" / "hook_fires.jsonl"
    _as_seat(monkeypatch, tmp_path / "seat_b")
    assert rcbf._fires_log() == tmp_path / "seat_b" / "hook_fires.jsonl"


def test_a_cut_surface_writes_one_withheld_row_with_its_name_event_and_cost(tmp_path, capsys):
    hr.register("UserPromptSubmit", "first", _surface("first", 6000))
    hr.register("UserPromptSubmit", "second_surface", _surface("second_surface", 6000))
    hr.main("UserPromptSubmit", {})
    capsys.readouterr()
    cut = [r for r in _rows(tmp_path / "fires.jsonl") if r["state"] == "withheld"]
    assert len(cut) == 1
    assert cut[0]["surface"] == "second_surface" and cut[0]["event"] == "UserPromptSubmit"
    assert cut[0]["bytes"] == 6001


def test_a_lane_that_fits_writes_no_withheld_row(tmp_path, capsys):
    hr.register("UserPromptSubmit", "small_a", _surface("small_a", 100))
    hr.register("UserPromptSubmit", "small_b", _surface("small_b", 100))
    hr.main("UserPromptSubmit", {})
    capsys.readouterr()
    rows = _rows(tmp_path / "fires.jsonl")
    assert [r["state"] for r in rows] == ["spoke", "spoke"], (
        "control: the spoke rows are still there"
    )


def test_the_cut_row_sits_beside_the_spoke_row_of_the_same_surface(tmp_path, capsys):
    hr.register("UserPromptSubmit", "first", _surface("first", 6000))
    hr.register("UserPromptSubmit", "second_surface", _surface("second_surface", 6000))
    hr.main("UserPromptSubmit", {})
    capsys.readouterr()
    states = [(r["surface"], r["state"]) for r in _rows(tmp_path / "fires.jsonl")]
    assert ("second_surface", "spoke") in states and ("second_surface", "withheld") in states


def test_only_what_the_final_packing_cut_is_recorded_as_cut(tmp_path, capsys):
    """A surface that the first pass cut and the reserve then let in was delivered, so it gets no cut row."""
    hr.register("UserPromptSubmit", "bigfirst", _surface("bigfirst", 9700))
    hr.register("UserPromptSubmit", "mid", _surface("mid", 400))
    hr.main("UserPromptSubmit", {})
    capsys.readouterr()
    cut = [r["surface"] for r in _rows(tmp_path / "fires.jsonl") if r["state"] == "withheld"]
    assert cut == ["bigfirst"]
