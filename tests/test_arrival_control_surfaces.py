"""The arrival control's two surfaces: registered on their own lane, silent unless armed, loud when broken.

Walk walk-08937fc4ebe8 (Feathers: what would stop silently if this moved; Knuth: empty and corrupt inputs). The surfaces
are thin wrappers over ``core/arrival_control.py``; they print a word or say nothing, and judge nothing.
"""

from __future__ import annotations

import pytest

from divineos.core import arrival_control as ac
from divineos.core import hook_router, hook_surfaces


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(ac, "_lane_path", lambda lane: tmp_path / f"arrival_{lane}.json")
    yield


def test_each_surface_is_registered_on_its_own_lane_and_no_other():
    hook_surfaces.install()
    lanes = {
        "arrival_control_post": "PostToolUse",
        "arrival_control_prompt": "UserPromptSubmit",
    }
    for name, own in lanes.items():
        assert name in hook_router.registered(own), f"{name} missing from {own}"
        for event in ("PreToolUse", "PostToolUse", "UserPromptSubmit", "Stop"):
            if event != own:
                assert name not in hook_router.registered(event), f"{name} must not be on {event}"


def test_unarmed_both_surfaces_say_nothing_and_create_nothing(tmp_path):
    for surface in (
        hook_surfaces.arrival_control_post_surface,
        hook_surfaces.arrival_control_prompt_surface,
    ):
        outcome = surface({})
        assert outcome.state == "nothing-to-say" and not outcome.output
    assert list(tmp_path.glob("arrival_*.json")) == []


def test_armed_a_surface_speaks_its_own_lane_once_then_is_silent():
    ac.start()
    first = hook_surfaces.arrival_control_post_surface({})
    assert first.state == "spoke" and "arrival-post-" in first.output
    second = hook_surfaces.arrival_control_post_surface({})
    assert second.state == "nothing-to-say"
    other = hook_surfaces.arrival_control_prompt_surface({})
    assert other.state == "spoke" and "arrival-prompt-" in other.output


def test_a_corrupt_state_file_is_declared_could_not_run_not_silence(tmp_path):
    (tmp_path / "arrival_post.json").write_text("{not json", encoding="utf-8")
    outcome = hook_surfaces.arrival_control_post_surface({})
    assert outcome.state == "could-not-run" and outcome.error
