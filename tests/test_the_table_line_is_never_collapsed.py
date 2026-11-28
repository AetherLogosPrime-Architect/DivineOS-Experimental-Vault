"""The game-table line arrives whole every time a game is live (walk-37f20eb1f1fa, 2026-11-28).

`answer_at_the_table` tells me where the answer goes when a game table is live (Dad, 2026-10-29: "you left the
table again"). It was unclassified in hook_router.COLLAPSE_POLICY, which the classification test flags, and the
three kinds (residual, info, never) all turn that test green. This pins the one that matters: a repeat of the live
line is delivered whole, never collapsed to a pointer, through the real router with the real policy entry.
"""

from __future__ import annotations

import pytest

from divineos.core import his_voice_is_at_a_table as at_table
from divineos.core import hook_router as hr
from divineos.core import hook_surfaces


@pytest.fixture(autouse=True)
def _own_router_and_dedup_memory(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))
    hr.clear()
    yield
    hr.clear()


def _only_the_table_surface(monkeypatch, live: bool):
    monkeypatch.setattr(at_table, "a_game_table_is_live", lambda: live)
    surface = hook_surfaces._prompt_text_surface(
        "answer_at_the_table",
        "divineos.core.his_voice_is_at_a_table",
        "answer_at_the_table_line",
        False,
    )
    hr.register("UserPromptSubmit", "answer_at_the_table", surface)


def _run(capsys):
    hr.main("UserPromptSubmit", {})
    return capsys.readouterr().out


def test_a_repeat_of_the_live_line_is_delivered_whole_every_time(monkeypatch, capsys):
    # Delivered whole is also what an unclassified surface does, so the decision itself is checked here too.
    assert hr.COLLAPSE_POLICY["answer_at_the_table"].kind == "never"
    _only_the_table_surface(monkeypatch, live=True)
    first = _run(capsys)
    second = _run(capsys)
    third = _run(capsys)
    for emission in (first, second, third):
        assert "A GAME TABLE IS LIVE" in emission
        assert "send_chat_message" in emission
        assert "re-emit suppressed" not in emission


def test_the_line_is_silent_when_no_table_is_live(monkeypatch, capsys):
    # The control: never-collapsed must not mean always-printed. No table, no line, with the classification in place.
    assert hr.COLLAPSE_POLICY["answer_at_the_table"].kind == "never"
    _only_the_table_surface(monkeypatch, live=False)
    assert "GAME TABLE" not in _run(capsys)
