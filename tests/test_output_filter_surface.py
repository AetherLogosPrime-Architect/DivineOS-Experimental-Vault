"""The output-filter door is registered and refuses through the real router; the same line without the filter passes.

A check nothing dispatches is an alarm with the cable coiled beside it, so this sends a real Bash payload through
`hook_router.main` the way the doorbell does. Design:
docs/drafts/a_divineos_command_with_a_filter_on_the_end_is_refused_first_slice_draft_2026-12-17.md
"""

from __future__ import annotations

from divineos.core import hook_router
from divineos.core.hook_surfaces import install, output_filter_surface


def _through_the_router(command: str, capsys) -> str:
    install()
    hook_router.main("PreToolUse", {"tool_name": "Bash", "tool_input": {"command": command}})
    printed = capsys.readouterr()
    return printed.out + printed.err


def test_the_surface_is_registered_on_pretooluse():
    install()
    assert "output_filter" in hook_router.registered("PreToolUse")


def test_a_filtered_divineos_command_is_refused_through_the_router(capsys):
    # No quotes in the line: the router speaks JSON, which escapes them, and this test is about the refusal arriving.
    everything = _through_the_router("divineos goal add x 2>&1 | tail -3", capsys)
    assert "output_filter" in everything, everything[:400]
    assert "OUTPUT FILTER" in everything, everything[:400]
    assert "run it whole:  divineos goal add x" in everything, everything[:400]


def test_the_same_command_without_the_filter_draws_no_refusal_from_this_door(capsys):
    everything = _through_the_router('divineos reflection-note "x"', capsys)
    assert "OUTPUT FILTER" not in everything


def test_a_filter_on_another_command_draws_no_refusal_from_this_door(capsys):
    everything = _through_the_router("git log --oneline | head -3", capsys)
    assert "OUTPUT FILTER" not in everything


def test_only_bash_is_judged():
    outcome = output_filter_surface(
        {"tool_name": "Write", "tool_input": {"command": "divineos x | tail"}}
    )
    assert outcome.state == "nothing-to-say"


def test_an_empty_command_says_nothing():
    outcome = output_filter_surface({"tool_name": "Bash", "tool_input": {"command": ""}})
    assert outcome.state == "nothing-to-say"
