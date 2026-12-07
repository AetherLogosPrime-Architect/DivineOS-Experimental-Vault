"""The goal gate steps aside for the goal command in every form it is really typed.

2026-12-07: a structural-fix row was filed twenty-three times saying the no-goal gate's message should
tell me to run the goal command alone, because my first try was chained with a cd and a pipe. Running
the real matcher on real shapes showed the cd and the pipe are accepted and only the python-module
spelling (`python -m divineos goal ...`, the form another gate teaches me) was refused. So the fix is
in the matcher, which now treats that spelling as the same command, and never in the message.
"""

import pytest

from divineos.hooks.pre_tool_use_gate import _is_engagement_clearing_command as clears

ACCEPTED = [
    'divineos goal add "x"',
    'cd "C:/DIVINE OS/DivineOS-Experimental-Aria-new" && divineos goal add "x"',
    'divineos goal add "x" | tail -3',
    '.venv/Scripts/python.exe -m divineos goal add "x"',
    'python -m divineos goal add "x"',
    'python3 -m divineos goal add "x"',
    '"C:\\DIVINE OS\\DivineOS-Experimental-Aria-new\\.venv\\Scripts\\python.exe" -m divineos goal add "x"',
    'cd "C:/DIVINE OS/DivineOS-Experimental-Aria-new" && .venv/Scripts/python.exe -m divineos goal add "x" | tail -3',
    ".venv/Scripts/python.exe -m divineos briefing",
    # The module name at the very end of the segment, and a capital letter in the interpreter
    # (the walk's boundary cases, 2026-12-07).
    ".venv/Scripts/python.exe -m divineos goal",
    '.venv/Scripts/Python.EXE -m divineos goal add "x"',
]

REFUSED = [
    "echo divineos goal add",
    'echo "python -m divineos goal add"',
    'python -m somethingelse goal add "x"',
    'divineos goalpost add "x"',
    ".venv/Scripts/python.exe -m divineos goalpost",
    ".venv/Scripts/python.exe -m divineos verify",
    "python -m pytest tests/ -q",
    "",
]


@pytest.mark.parametrize("command", ACCEPTED)
def test_every_real_spelling_of_a_consult_command_clears_the_gate(command):
    assert clears(command) is True, command


@pytest.mark.parametrize("command", REFUSED)
def test_a_mention_a_lookalike_or_another_command_does_not(command):
    assert clears(command) is False, command


def test_the_whole_gate_steps_aside_for_the_python_spelling_with_no_goal_set(monkeypatch, tmp_path):
    """The gate refusing its own remedy, end to end (the walk's rung two): no goal set, the
    command is the python spelling of the goal command, and the real decision lets it through.
    The control beside it, an ordinary command, is still refused for the missing goal."""
    from divineos.core import (
        briefing_id,
        compass_required_marker,
        consultation_tracker,
        correction_marker,
        hedge_marker,
        hud_handoff,
        hud_state,
        mansion_quiet_marker,
        pull_detection,
        session_briefing_gate,
        stale_engagement,
    )
    from divineos.hooks import pre_tool_use_gate

    monkeypatch.setattr(hud_handoff, "was_briefing_loaded", lambda: True)
    monkeypatch.setattr(session_briefing_gate, "briefing_loaded_this_session", lambda: True)
    monkeypatch.setattr(briefing_id, "is_fresh", lambda *a, **k: True)
    monkeypatch.setattr(hud_handoff, "compass_staleness_status", lambda: {"stale": False})
    monkeypatch.setattr(mansion_quiet_marker, "is_quiet_active", lambda: False)
    monkeypatch.setattr(stale_engagement, "blocked_areas", lambda: [])
    monkeypatch.setattr(pull_detection, "last_check", lambda: None)
    for mod in (correction_marker, compass_required_marker, hedge_marker):
        monkeypatch.setattr(mod, "marker_path", lambda _m=mod: tmp_path / f"{_m.__name__}.json")
    monkeypatch.setattr(hud_state, "has_session_fresh_goal", lambda *a, **k: False)
    monkeypatch.setattr(hud_handoff, "engagement_status", lambda: {"engaged": True})
    monkeypatch.setattr(
        consultation_tracker, "consultation_gate_status", lambda *a, **k: {"stale": False}
    )

    def decide(command):
        return pre_tool_use_gate._check_gates(
            {"tool_name": "Bash", "tool_input": {"command": command}}
        )

    refused = decide("ls -la")
    assert refused is not None
    assert "No goal set" in refused["hookSpecificOutput"]["permissionDecisionReason"]
    assert decide('.venv/Scripts/python.exe -m divineos goal add "work"') is None
