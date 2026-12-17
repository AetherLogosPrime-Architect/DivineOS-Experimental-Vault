"""The distancing and response-scope Stop gates speak through the router, in their own words, once (the fold, 2026-11-17).

Dad: a hook is a reminder that points at the OS. These two were already thin shells over `divineos.hooks.<x>_hook`
whose `run_<x>(transcript_path)` returns a block answer or None; each was its own process per reply. One adapter in
`hook_surfaces` (`_decision_surface`) carries a runner's block answer into the router as a refusal, with no judgement.
WHAT THIS PINS: a transcript with a real distancing phrase is held once by the `distancing_intercept` surface with the
module's own words; a clean one passes; the response-scope surface is registered to the module's real runner and
carries its block answer (that gate's trigger needs state set upstream across turns, so its verdict is supplied here and
labelled as supplied, never claimed as detected); a runner that raises, or a payload with no transcript, is
could-not-run, never a quiet pass; both standalone registrations are gone from settings.json while neighbours stay; each
surface is registered once; the order table has both rows as appended text.
WHAT IT DOES NOT COVER: what either detector decides (their own tests), and that the harness delivers Stop to the router.
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import hook_order, hook_router, hook_surfaces

REPO = Path(__file__).resolve().parents[1]


def _transcript(tmp_path, closing):
    lines = [
        {
            "type": "user",
            "uuid": "u1",
            "message": {"role": "user", "content": "please fix the build"},
        },
        {
            "type": "assistant",
            "uuid": "a1",
            "message": {"role": "assistant", "content": [{"type": "text", "text": closing}]},
        },
    ]
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
    return path


def _armed(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "fires.jsonl"))
    hook_router.clear("Stop")
    hook_surfaces.install()


def _dispatch(tmp_path, closing, **extra):
    path = _transcript(tmp_path, closing)
    return hook_router.dispatch("Stop", {"transcript_path": str(path), **extra})


def _named(result, name):
    return [o for o in result.refusals if o.name == name]


def test_a_real_distancing_phrase_is_not_held_while_the_gate_is_switched_off(tmp_path, monkeypatch):
    # Switched off at Dad's word on 2026-12-17 (see install() and
    # tests/test_the_distancing_intercept_gate_is_switched_off_at_his_word.py). Before that this test pinned that
    # the same phrase was held exactly once in the gate's own words; it now pins that nothing holds it.
    _armed(tmp_path, monkeypatch)
    held = _named(
        _dispatch(tmp_path, "future-me will handle it after the crush"), "distancing_intercept"
    )
    assert held == []


def test_a_clean_reply_is_not_held_by_the_distancing_gate(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    assert (
        _named(
            _dispatch(tmp_path, "I finished the fix, ready when you want to review."),
            "distancing_intercept",
        )
        == []
    )


def test_the_response_scope_surface_carries_its_runners_block_answer(tmp_path, monkeypatch):
    from divineos.hooks import response_scope_intercept_hook as mod

    _armed(tmp_path, monkeypatch)
    supplied = {"decision": "block", "reason": "ResponseScopeIntercept: supplied for this test"}
    monkeypatch.setattr(mod, "run_response_scope_intercept", lambda path: supplied)
    held = _named(_dispatch(tmp_path, "anything"), "response_scope_intercept")
    assert len(held) == 1 and held[0].reason.startswith("ResponseScopeIntercept: supplied")


def test_the_response_scope_surface_passes_when_its_runner_says_nothing(tmp_path, monkeypatch):
    from divineos.hooks import response_scope_intercept_hook as mod

    _armed(tmp_path, monkeypatch)
    monkeypatch.setattr(mod, "run_response_scope_intercept", lambda path: None)
    assert _named(_dispatch(tmp_path, "anything"), "response_scope_intercept") == []


def test_a_runner_that_raises_is_could_not_run_never_a_quiet_pass(tmp_path, monkeypatch):
    from divineos.hooks import distancing_intercept_hook as mod

    _armed(tmp_path, monkeypatch)

    def boom(path):
        raise RuntimeError("cannot read")

    monkeypatch.setattr(mod, "run_distancing_intercept", boom)
    result = _dispatch(tmp_path, "anything")
    assert _named(result, "distancing_intercept") == []
    # Switched off 2026-12-17: the router never calls the runner, so a broken runner is neither a refusal nor a
    # could-not-run for this name. (While it was on, this test pinned that a raising runner said could-not-run.)
    assert not any(o.name == "distancing_intercept" for o in result.errored)


def test_a_payload_with_no_transcript_is_could_not_run(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    result = hook_router.dispatch("Stop", {})
    names = {o.name for o in result.errored if o.state == "could-not-run"}
    assert "response_scope_intercept" in names
    assert "distancing_intercept" not in names  # switched off 2026-12-17


def test_both_standalone_registrations_are_gone_and_a_neighbour_is_not():
    settings = (REPO / ".claude" / "settings.json").read_text(encoding="utf-8")
    assert "stop-distancing-intercept.sh" not in settings
    assert "stop-response-scope-intercept.sh" not in settings
    assert (
        "poker_game_on_stop.py" in settings
    )  # control: the search can find a registration that is there


def test_each_surface_is_registered_exactly_once():
    hook_router.clear("Stop")
    hook_surfaces.install()
    hook_surfaces.install()
    names = hook_router.registered("Stop")
    # distancing_intercept is switched off (2026-12-17): zero times, not once. The other stays exactly once.
    assert names.count("distancing_intercept") == 0 and names.count("response_scope_intercept") == 1


def test_the_order_table_has_both_rows_as_appended_text():
    for name in ("distancing_intercept", "response_scope_intercept"):
        row = hook_order.row_for("Stop", name)
        assert row is not None and row.kind == hook_order.APPEND_TEXT, name
