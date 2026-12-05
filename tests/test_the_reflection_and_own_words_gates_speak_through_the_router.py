"""The reflection room and the own-words link speak through the Stop router (the fold, batch B, 2026-11-17).

Dad: a hook is a reminder that points at the OS. Both were scripts whose judgement was already in core but whose
orchestration sat in the script's `main`. The orchestration is now `reflection_room.reason_for_stop(data)` and
`own_words_stop.run_for_stop(data)`; the scripts are thin doors; each has a router surface.
WHAT THIS PINS, through the real router and real transcripts: a work turn with a stumble and no reflection is held
once with the room's own words; a reflection that takes the stumble up passes; owed lines are filed on the first pass
AND on the retry (the hold stands aside for a retry, the filing never does); the own-words surface never refuses (a
problem is could-not-run, printed, never a block); a payload with no transcript is could-not-run for the room; both
standalone registrations are gone from settings.json while a neighbour stays; each surface is registered once; the
order table has the room as a tool call and the link as record-only.
WHAT IT DOES NOT COVER: what the memory link finds (its own tests), and that the harness delivers Stop to the router.
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import hook_order, hook_router, hook_surfaces

REPO = Path(__file__).resolve().parents[1]

REFUSAL = (
    "PreToolUse:Edit hook error: [bash .claude/hooks/work-item-doorman.sh]: \n"
    "THE BUILD FLOW DOORMAN -- the front of the flow"
)


def _his(text):
    return {"type": "user", "uuid": "u1", "message": {"role": "user", "content": text}}


def _tool():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


def _error(text):
    return {
        "type": "user",
        "message": {"content": [{"type": "tool_result", "is_error": True, "content": text}]},
    }


def _say(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _payload(tmp_path, reply, **extra):
    records = [_his("fix the door please"), _tool(), _error(REFUSAL), _say(reply)]
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return {"transcript_path": str(path), **extra}


def _armed(tmp_path, monkeypatch):
    from divineos.core import ask_after_his_words

    # The real memory search is the link's own tests' business; here it says nothing, so these stay fast and exact.
    monkeypatch.setattr(ask_after_his_words, "check", lambda text, *a, **k: ("nothing", None))
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "fires.jsonl"))
    monkeypatch.setenv(
        "DIVINEOS_HOME", str(tmp_path / "home")
    )  # the notes, the marks and the tracker live here
    hook_router.clear("Stop")
    hook_surfaces.install()


def _named(result, name):
    return [o for o in result.refusals if o.name == name]


def test_a_stumble_with_no_reflection_is_held_once_in_the_rooms_own_words(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    result = hook_router.dispatch("Stop", _payload(tmp_path, "Done."))
    held = _named(result, "reflection_room")
    assert len(held) == 1, "the refusal must appear exactly once, not once per door"
    assert "WHAT STUMBLED THIS WORK TURN" in held[0].reason
    assert "divineos reflection-note" in held[0].reason


def test_a_reflection_that_takes_the_stumble_up_passes(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    reply = (
        "work\n\n## REFLECTION\nThe work-item-doorman stopped me.\n"
        "fixed by structure: search runs first\n\n## INNER CIRCLE\nDad"
    )
    assert _named(hook_router.dispatch("Stop", _payload(tmp_path, reply)), "reflection_room") == []


def test_a_retry_is_not_held_again_but_its_owed_lines_are_still_filed(tmp_path, monkeypatch):
    from divineos.core import reflection_room as room

    _armed(tmp_path, monkeypatch)
    filed = []
    monkeypatch.setattr(
        room, "file_owed", lambda lines, stumbles=None: filed.append(list(lines)) or []
    )
    reply = "work\n\n## REFLECTION\nThe doorman stopped me. owed: a doorman that names its accepted file\n\n## INNER CIRCLE\nDad"
    result = hook_router.dispatch("Stop", _payload(tmp_path, reply, stop_hook_active=True))
    assert _named(result, "reflection_room") == []  # the hold stands aside for a retry...
    assert (
        filed and "a doorman that names its accepted file" in filed[0][0]
    )  # ...the filing never does


def test_a_payload_with_no_transcript_is_could_not_run_for_the_room(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    result = hook_router.dispatch("Stop", {})
    assert any(o.name == "reflection_room" and o.state == "could-not-run" for o in result.errored)


def test_the_own_words_surface_never_refuses_and_a_problem_is_could_not_run(tmp_path, monkeypatch):
    from divineos.core import own_words_stop

    _armed(tmp_path, monkeypatch)
    monkeypatch.setattr(own_words_stop, "my_words", lambda records: "some of my own words")
    from divineos.core import warm_desk

    monkeypatch.setattr(
        warm_desk, "ask_the_desk", lambda text, session: ("could-not-look", "the store is locked")
    )
    result = hook_router.dispatch("Stop", _payload(tmp_path, "Done."))
    assert _named(result, "own_words_link") == []
    assert any(o.name == "own_words_link" and o.state == "could-not-run" for o in result.errored)


def test_the_own_words_surface_leaves_what_it_found_for_the_next_message(tmp_path, monkeypatch):
    from divineos.core import own_words_stop

    _armed(tmp_path, monkeypatch)
    left = []
    monkeypatch.setattr(own_words_stop, "my_words", lambda records: "some of my own words")
    from divineos.core import warm_desk

    monkeypatch.setattr(
        warm_desk,
        "ask_the_desk",
        lambda text, session: ("found", "WHAT I JUST SAID BROUGHT THIS UP"),
    )
    monkeypatch.setattr(
        own_words_stop, "leave_for_next_message", lambda session, part: left.append(part)
    )
    result = hook_router.dispatch("Stop", _payload(tmp_path, "Done.", session_id="s1"))
    assert _named(result, "own_words_link") == []
    assert any("BROUGHT THIS UP" in part for part in left)


def test_the_own_words_surface_stands_aside_for_a_retry_and_for_a_subagent(tmp_path, monkeypatch):
    from divineos.core import own_words_stop

    _armed(tmp_path, monkeypatch)
    called = []
    monkeypatch.setattr(own_words_stop, "my_words", lambda records: called.append(1) or "x")
    hook_router.dispatch("Stop", _payload(tmp_path, "Done.", stop_hook_active=True))
    hook_router.dispatch("Stop", _payload(tmp_path, "Done.", agent_id="sub-1"))
    assert called == []


def test_both_standalone_registrations_are_gone_and_a_neighbour_is_not():
    settings = (REPO / ".claude" / "settings.json").read_text(encoding="utf-8")
    assert "reflection_room_stop.py" not in settings
    assert "own_words_link_stop.py" not in settings
    assert (
        "poker_game_on_stop.py" in settings
    )  # control: the search can find a registration that is there


def test_each_surface_is_registered_exactly_once():
    hook_router.clear("Stop")
    hook_surfaces.install()
    hook_surfaces.install()
    names = hook_router.registered("Stop")
    assert names.count("reflection_room") == 1 and names.count("own_words_link") == 1


def test_the_order_table_has_the_room_as_a_tool_call_and_the_link_as_record_only():
    room_row = hook_order.row_for("Stop", "reflection_room")
    link_row = hook_order.row_for("Stop", "own_words_link")
    assert room_row is not None and room_row.kind == hook_order.TOOL_CALL
    assert link_row is not None and link_row.kind == hook_order.RECORD_ONLY
