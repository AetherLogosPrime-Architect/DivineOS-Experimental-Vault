"""Text a PreToolUse surface speaks must reach the model, so the doorbell speaks it the documented way.

Measured 2026-11-28 in my own session transcript (522 MB), by record kind: the commit-time WWND prime, which
rides the router as a surface returning `output`, was recorded 1,062 times as a hook that SUCCEEDED and 0 times as
`hook_additional_context`; the state-block gate, which prints `hookSpecificOutput.additionalContext` JSON, was
recorded 239 times as both. The prime ran every time and never arrived.

The hooks reference documents `hookSpecificOutput.additionalContext` as the PreToolUse route to context, states
that plain stdout reaches the model on UserPromptSubmit and SessionStart, and says nothing for PreToolUse either
way. The measurement says plain stdout does not arrive there. So the doorbell wraps a PreToolUse surface's text in
that JSON, and leaves the events where plain stdout is documented to arrive exactly as they were.

Registered is not live, and live is not arriving (test_the_context_hook_must_actually_emit.py).
"""

from __future__ import annotations

import json

import pytest

from divineos.core import hook_router

PAYLOAD = {"tool_name": "Bash", "tool_input": {"command": "echo hi"}}


@pytest.fixture(autouse=True)
def _clean_registry(tmp_path, monkeypatch):
    # The collapse memory is a real file keyed by surface name; a test that shares it would overwrite the
    # live page's memory (the first version of these tests did, under the name refusal_stretch).
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))
    saved = {e: list(s) for e, s in hook_router._REGISTRY.items()}
    hook_router.clear()
    yield
    for event, surfaces in saved.items():
        hook_router._REGISTRY[event] = surfaces


def _speaker(name, text):
    def surface(payload):
        return hook_router.SurfaceOutcome(name=name, output=text, state="spoke")

    return surface


def _refuser(name, reason, json_deny=False):
    def surface(payload):
        return hook_router.SurfaceOutcome(
            name=name, refused=True, reason=reason, state="spoke", json_deny=json_deny
        )

    return surface


def test_pretooluse_text_is_delivered_as_additional_context_json(capsys):
    hook_router.register("PreToolUse", "prime", _speaker("prime", "REMEMBER THE FENCE"))
    code = hook_router.main("PreToolUse", PAYLOAD)
    out = capsys.readouterr().out
    assert code == 0
    shape = json.loads(out)["hookSpecificOutput"]
    assert shape["hookEventName"] == "PreToolUse"
    assert "REMEMBER THE FENCE" in shape["additionalContext"]
    assert "permissionDecision" not in shape


def test_posttooluse_text_is_delivered_as_additional_context_json_too(capsys):
    """Measured 2026-11-28: the refusal-stretch page a PostToolUse surface speaks (meant for me) was recorded
    as a hook that succeeded 9,730 times and handed to the model 0 times when it went out as plain stdout.
    The hooks reference documents the nested additionalContext form for PostToolUse as well."""
    hook_router.register("PostToolUse", "page", _speaker("page", "A PAGE FOR ME"))
    code = hook_router.main("PostToolUse", PAYLOAD)
    shape = json.loads(capsys.readouterr().out)["hookSpecificOutput"]
    assert code == 0
    assert shape["hookEventName"] == "PostToolUse"
    assert "A PAGE FOR ME" in shape["additionalContext"]


def test_an_unchanged_posttooluse_page_collapses_to_a_pointer_and_a_changed_one_returns_whole(
    capsys, monkeypatch
):
    """Once its text arrives it would arrive on every tool call; unchanged text is the wallpaper he named."""
    text = {"now": "THE SAME PAGE " * 60}
    hook_router.register(
        "PostToolUse",
        "refusal_stretch",
        lambda p: hook_router.SurfaceOutcome(
            name="refusal_stretch", output=text["now"], state="spoke"
        ),
    )
    hook_router.main("PostToolUse", PAYLOAD)
    first = capsys.readouterr().out
    hook_router.main("PostToolUse", PAYLOAD)
    second = capsys.readouterr().out
    text["now"] = "A CHANGED PAGE " * 60
    hook_router.main("PostToolUse", PAYLOAD)
    third = capsys.readouterr().out
    assert "THE SAME PAGE" in first
    assert "re-emit suppressed" in second and "THE SAME PAGE THE SAME PAGE" not in second
    assert "A CHANGED PAGE" in third


def _page(count=147):
    return (
        "## REFUSALS THIS SESSION\n\n"
        f"  {count} refusal(s) recorded, across 10 gate(s).\n\n"
        "   32  build-door.sh\n   30  run-tests.sh\n   15  check-council-required.sh\n\n"
        "  build-door.sh has refused 32 times. If that is the same refusal repeating, it is one cause\n"
        "  wearing several faces.\n"
    ) * 3


def _speak_page(capsys, text):
    hook_router.main("PostToolUse", PAYLOAD)
    return capsys.readouterr().out


def _register_page(text):
    hook_router.register(
        "PostToolUse",
        "refusal_stretch",
        lambda p: hook_router.SurfaceOutcome(
            name="refusal_stretch", output=text["now"], state="spoke"
        ),
    )


def test_the_one_line_says_what_the_page_said_so_the_hash_is_not_all_i_am_left_with(capsys):
    """Aria 2026-11-28, point 3: 'the hash means nothing to me'. The collapsed line carries the count it
    stands for and the worst gate, so the one line alone says what the page said."""
    text = {"now": _page()}
    _register_page(text)
    _speak_page(capsys, text)
    second = json.loads(_speak_page(capsys, text))["hookSpecificOutput"]["additionalContext"]
    assert "re-emit suppressed" in second
    assert "147 refusal(s) recorded" in second
    assert "build-door.sh" in second
    assert len(second) < 600


def test_a_compaction_brings_the_whole_page_back(capsys):
    """Aria 2026-11-28, point 1: after a compaction 'unchanged' is false for me even though the hash is.
    The PostCompact hook calls context_dedup.on_compaction(), which forgets every suppression."""
    from divineos.core.context_dedup import on_compaction

    text = {"now": _page()}
    _register_page(text)
    first = _speak_page(capsys, text)
    second = _speak_page(capsys, text)
    on_compaction()
    third = _speak_page(capsys, text)
    assert "re-emit suppressed" not in first
    assert "re-emit suppressed" in second
    assert "re-emit suppressed" not in third and "build-door.sh" in third


def test_an_unchanged_page_comes_back_whole_each_refresh_window_so_a_missed_one_is_not_lost(
    capsys, monkeypatch
):
    """Aria 2026-11-28, point 2: the suppression refreshes its own clock on every repeat, so an unchanged
    page would never return during continuous use, and a page that landed among tool output and went unread
    would be gone for good. The policy names a refresh window; each new window re-emits whole."""
    import time

    clock = {"t": 1_000_000.0}
    monkeypatch.setattr(time, "time", lambda: clock["t"])
    text = {"now": _page()}
    _register_page(text)
    first = _speak_page(capsys, text)
    clock["t"] += 60
    second = _speak_page(capsys, text)
    clock["t"] += 700
    third = _speak_page(capsys, text)
    assert "re-emit suppressed" not in first
    assert "re-emit suppressed" in second
    assert "re-emit suppressed" not in third


def test_a_pretooluse_surface_with_nothing_to_say_prints_nothing(capsys):
    hook_router.register("PreToolUse", "quiet", lambda p: None)
    assert hook_router.main("PreToolUse", PAYLOAD) == 0
    assert capsys.readouterr().out == ""


def test_user_prompt_submit_keeps_its_plain_stdout_because_that_is_where_it_is_documented(capsys):
    hook_router.register("UserPromptSubmit", "prime", _speaker("prime", "PLAIN TEXT"))
    hook_router.main("UserPromptSubmit", {})
    assert capsys.readouterr().out.strip() == "PLAIN TEXT"


def test_session_start_keeps_its_plain_stdout(capsys):
    hook_router.register("SessionStart", "prime", _speaker("prime", "PLAIN TEXT"))
    hook_router.main("SessionStart", {})
    assert capsys.readouterr().out.strip() == "PLAIN TEXT"


def test_a_json_refusal_carries_the_spoken_text_in_the_same_json_and_loses_neither(capsys):
    hook_router.register("PreToolUse", "prime", _speaker("prime", "ALSO REMEMBER THIS"))
    hook_router.register("PreToolUse", "deny", _refuser("deny", "NOT THIS ONE", json_deny=True))
    hook_router.main("PreToolUse", PAYLOAD)
    shape = json.loads(capsys.readouterr().out)["hookSpecificOutput"]
    assert shape["permissionDecision"] == "deny"
    assert "NOT THIS ONE" in shape["permissionDecisionReason"]
    assert "ALSO REMEMBER THIS" in shape["additionalContext"]


def test_an_exit_two_refusal_still_blocks_and_its_reason_is_on_stderr(capsys):
    hook_router.register("PreToolUse", "prime", _speaker("prime", "SPOKEN"))
    hook_router.register("PreToolUse", "deny", _refuser("deny", "BLOCKED FOR THIS"))
    code = hook_router.main("PreToolUse", PAYLOAD)
    captured = capsys.readouterr()
    assert code == 2
    assert "BLOCKED FOR THIS" in captured.err


def test_text_that_would_be_withheld_over_the_budget_is_still_named_not_lost(capsys):
    big = "x" * (hook_router.DELIVERY_BUDGET + 500)
    hook_router.register("PreToolUse", "huge", _speaker("huge", big))
    hook_router.main("PreToolUse", PAYLOAD)
    captured = capsys.readouterr()
    assert "huge" in captured.err and "withheld" in captured.err
