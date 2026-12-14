"""A page the router cuts is not recorded as shown, so it does not come back next turn as a pointer to nothing.

2026-12-14. `context_dedup.should_emit` records a page the first time it sees it, and `_collapse_repeats` calls it BEFORE
`deliverable()` packs and cuts. A collapse-class page that the packing then cuts was already recorded as delivered, so
the next turn's identical page collapsed to "re-emit suppressed" for text I never received, and an identical page that
returns inside the window also refreshes the time stamp, so the suppression lasts as long as the text stays the same.
Found by reading the order of the calls (Aether's letters of 2026-12-14); I confirmed it in the code. Walk
walk-3ef5047d4bd8, nine lenses.

NOT CLAIMED: that this has happened to a real page (no live case was caught), that a page packed and filed in the
drawer is affected (it is correctly recorded), or that the router can know what I received.
"""

from __future__ import annotations

import pytest

from divineos.core import context_dedup as cd
from divineos.core import hook_router as hr
from divineos.core.hook_router import SurfaceOutcome


@pytest.fixture(autouse=True)
def _clean(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))
    monkeypatch.setitem(hr.COLLAPSE_POLICY, "cutme", hr.CollapsePolicy(kind="info", why="test"))
    monkeypatch.setitem(hr.COLLAPSE_POLICY, "neverbig", hr.CollapsePolicy(kind="never", why="test"))
    hr.clear()
    yield
    hr.clear()


def _surface(name, text):
    return lambda payload: SurfaceOutcome(name=name, output=text)


def _run(capsys):
    hr.main("UserPromptSubmit", {})
    return capsys.readouterr().out


def test_a_collapse_class_page_that_is_cut_comes_back_in_full_next_turn(capsys):
    page = "CUT ME " * 400  # about 2.8 KB
    turn = {"n": 0}

    def filler(payload):
        turn["n"] += 1
        return SurfaceOutcome(name="bigfirst", output="B" * 9000 if turn["n"] == 1 else "small")

    hr.register("UserPromptSubmit", "bigfirst", filler)
    hr.register("UserPromptSubmit", "cutme", _surface("cutme", page))
    first = _run(capsys)
    assert "CUT ME" not in first, "control: the page really was cut on the first turn"
    second = _run(capsys)
    assert page.strip() in second, "the identical page must be delivered in full once there is room"
    assert "re-emit suppressed" not in second


def test_a_page_delivered_earlier_keeps_its_record_when_something_else_is_cut(capsys):
    """Aether's pin: forget only what THIS dispatch recorded."""
    page = "KEEP ME " * 100
    hr.register("UserPromptSubmit", "cutme", _surface("cutme", page))
    _run(capsys)  # turn one delivers and records it
    assert "router:cutme" in cd._load()
    hr.register("UserPromptSubmit", "huge", _surface("huge", "H" * (hr.DELIVERY_BUDGET + 1)))
    second = _run(capsys)  # turn two: the pointer fits, the huge surface is cut
    assert "re-emit suppressed" in second
    assert "router:cutme" in cd._load(), "a page delivered earlier is not erased by a cut elsewhere"


def test_a_never_class_surface_that_is_cut_leaves_no_record_to_forget(capsys):
    hr.register(
        "UserPromptSubmit", "neverbig", _surface("neverbig", "N" * (hr.DELIVERY_BUDGET + 1))
    )
    _run(capsys)
    assert "router:neverbig" not in cd._load()


def test_a_quiet_lane_forgets_nothing(capsys):
    page = "QUIET " * 50
    hr.register("UserPromptSubmit", "cutme", _surface("cutme", page))
    _run(capsys)
    second = _run(capsys)
    assert "re-emit suppressed" in second, (
        "unchanged behaviour: a repeat still collapses when nothing is cut"
    )
    assert "router:cutme" in cd._load()


def test_forget_pops_only_the_named_key():
    cd.should_emit("router:one", "first page")
    cd.should_emit("router:two", "second page")
    cd.forget("router:one")
    state = cd._load()
    assert "router:one" not in state and "router:two" in state


def test_forget_of_an_unknown_key_does_nothing_and_does_not_raise():
    cd.forget("router:never_seen")
    assert "router:never_seen" not in cd._load()
