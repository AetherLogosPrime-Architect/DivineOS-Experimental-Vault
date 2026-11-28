"""The router's record says how long each surface took, so a slow doorbell can be traced to the surface behind it.

Why (2026-11-28): the PreToolUse doorbell skipped the three PR gates on 2 of 447 calls (11.4 s and 9.5 s) and the
record kept each surface's OUTCOME but not its duration, so which surface ate the time could only be inferred from
two must-read notes. Walk walk-641d12b8c364.

How the number must be read (the walk's findings, pinned here):
 - it is the time the doorbell spent in that surface, one after another, which is waiting time; it is never to be
   summed across doorbells and called waiting;
 - a surface cut at its budget keeps running in a thread nobody waits for, so its number is how long the doorbell
   WAITED, and its state stays errored beside it;
 - a surface the doorbell never started has NO number, so a missing one never reads as instant;
 - the four keys that were there before are unchanged, and nothing reads the number to decide anything.
"""

from __future__ import annotations

import json
import time

import pytest

from divineos.core import hook_router as hr
from divineos.core.hook_router import SurfaceOutcome

BASH = {"tool_name": "Bash", "tool_input": {}}


@pytest.fixture(autouse=True)
def _clean(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "fires.jsonl"))
    saved_scope = dict(hr._SCOPE)
    hr.clear()
    yield
    hr.clear()
    hr._SCOPE.clear()
    hr._SCOPE.update(saved_scope)


def _rows(tmp_path):
    path = tmp_path / "fires.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _by_surface(tmp_path):
    return {r["surface"]: r for r in _rows(tmp_path)}


def _sleeper(name, seconds):
    def surface(payload):
        time.sleep(seconds)
        return SurfaceOutcome(name=name, state="nothing-to-say")

    return surface


def test_a_surface_that_takes_time_leaves_its_seconds_on_its_row(tmp_path):
    hr.register("PreToolUse", "slowish", _sleeper("slowish", 0.2))
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    assert _by_surface(tmp_path)["slowish"]["s"] >= 0.2


def test_a_quick_surface_has_a_small_number_so_the_number_can_tell_them_apart(tmp_path):
    hr.register(
        "PreToolUse", "quick", lambda p: SurfaceOutcome(name="quick", state="nothing-to-say")
    )
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    assert 0 <= _by_surface(tmp_path)["quick"]["s"] < 0.15


def test_the_slow_surface_among_several_can_be_named_from_the_rows(tmp_path):
    """The failure this exists for, traced: three surfaces in a row, one of them eating the time."""
    hr.register("PreToolUse", "first", _sleeper("first", 0.05))
    hr.register("PreToolUse", "the_slow_one", _sleeper("the_slow_one", 0.4))
    hr.register("PreToolUse", "third", _sleeper("third", 0.1))
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    rows = _by_surface(tmp_path)
    assert max(rows, key=lambda name: rows[name]["s"]) == "the_slow_one"


def test_a_surface_the_doorbell_ran_out_of_time_before_reaching_has_no_seconds(tmp_path):
    hr.register("PreToolUse", "one", _sleeper("one", 0.3))
    hr.register("PreToolUse", "two", _sleeper("two", 0.3))
    hr.register("PreToolUse", "never_reached", lambda p: SurfaceOutcome(name="never_reached"))
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=0.4)
    rows = _by_surface(tmp_path)
    assert rows["never_reached"]["state"] == "errored"
    assert "s" not in rows["never_reached"], "a missing number must never read as instant"


def test_a_surface_cut_at_its_budget_carries_the_wait_and_stays_errored(tmp_path):
    hr.register("PreToolUse", "overruns", _sleeper("overruns", 2.0))
    hr.dispatch("PreToolUse", BASH, surface_budget=0.3, event_budget=9)
    row = _by_surface(tmp_path)["overruns"]
    assert row["state"] == "errored"
    assert 0.25 <= row["s"] < 1.0, (
        "the doorbell waited about its budget, not the surface's true time"
    )


def test_a_surface_that_raises_still_gets_its_seconds(tmp_path):
    def boom(payload):
        time.sleep(0.1)
        raise RuntimeError("bad")

    hr.register("PreToolUse", "boom", boom)
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    row = _by_surface(tmp_path)["boom"]
    assert row["state"] == "errored" and row["s"] >= 0.1


def test_the_four_old_keys_are_unchanged_and_the_seconds_are_the_only_addition(tmp_path):
    hr.register("PreToolUse", "a", lambda p: SurfaceOutcome(name="a", state="spoke", output="x"))
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    row = _rows(tmp_path)[0]
    assert set(row) == {"t", "event", "surface", "state", "s"}
    assert row["event"] == "PreToolUse" and row["surface"] == "a" and row["state"] == "spoke"


def test_a_surface_out_of_scope_for_the_tool_is_not_in_the_record_at_all(tmp_path):
    hr.register("PreToolUse", "agents_only", _sleeper("agents_only", 0.1), tools=("Agent",))
    hr.register("PreToolUse", "bash", _sleeper("bash", 0.01))
    hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    assert set(_by_surface(tmp_path)) == {"bash"}


def test_nothing_in_the_dispatch_result_changes_because_of_the_stopwatch(tmp_path):
    hr.register(
        "PreToolUse",
        "speaks",
        lambda p: SurfaceOutcome(name="speaks", output="hello", state="spoke"),
    )
    hr.register(
        "PreToolUse", "refuses", lambda p: SurfaceOutcome(name="refuses", refused=True, reason="no")
    )
    result = hr.dispatch("PreToolUse", BASH, surface_budget=5, event_budget=9)
    assert [o.name for o in result.ran] == ["speaks"]
    assert [o.name for o in result.refusals] == ["refuses"]
