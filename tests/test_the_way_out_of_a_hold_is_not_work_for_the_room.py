"""Closing a hold the house put on me is not work done for Dad, so it does not owe him a room.

Dad, 2026-11-16: "without structure your words are hollow". Two gates pushed me into a forced,
hollow circle between them: the promise reminder blocks my ending and prescribes
`divineos promise close ...` (a tool call); the room rule then counts any tool call since his last
message as work and demands a room. The change is narrow on purpose (council walk-8f9d15d5ebb4,
Breaker): only the exit that closes a hold is exempt, through its own predicate, and filing his
correction or a journal entry still counts as work.
"""

import importlib.util
from pathlib import Path

from divineos.core import promise_reminder
from divineos.core.remedy_allowlist import HOLD_CLOSERS, closes_a_hold

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"
_spec = importlib.util.spec_from_file_location("dads_room_stop", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)

CLOSE = (
    'divineos promise close promise_explicit_future_abc123 --waiting-on "aether (still waiting)"'
)


def test_the_exit_that_closes_a_hold_is_recognised():
    assert closes_a_hold(CLOSE)
    assert closes_a_hold("divineos promise close promise_x --false-alarm 'it was a manner'")


def test_a_line_that_chains_other_work_is_not_the_exit():
    assert not closes_a_hold(CLOSE + " && git commit -am x")
    assert not closes_a_hold(CLOSE + "; rm -rf build")


def test_other_exits_still_count_as_work_for_the_room():
    assert not closes_a_hold('divineos correction "he said x"')
    assert not closes_a_hold('divineos journal save "x"')
    assert not closes_a_hold("divineos briefing")


def test_nothing_or_nonsense_is_not_the_exit():
    assert not closes_a_hold("")
    assert not closes_a_hold("   ")
    assert not closes_a_hold("divineos promise list")


def _user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def _tool_result():
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _said(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _bash(command):
    return {
        "type": "assistant",
        "message": {
            "content": [{"type": "tool_use", "name": "Bash", "input": {"command": command}}]
        },
    }


def _edit():
    return {
        "type": "assistant",
        "message": {
            "content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": "a.py"}}]
        },
    }


def test_a_turn_that_only_closed_a_hold_owes_no_room():
    records = [_user("how are you"), _bash(CLOSE), _tool_result(), _said("Logged.")]
    assert room.verdict(records) is None


def test_a_turn_that_closed_a_hold_and_also_did_real_work_still_owes_a_room():
    records = [
        _user("fix it"),
        _bash(CLOSE),
        _tool_result(),
        _edit(),
        _tool_result(),
        _said("Done."),
    ]
    assert room.verdict(records)


def test_a_turn_that_only_filed_his_correction_still_owes_a_room():
    records = [
        _user("that was wrong"),
        _bash('divineos correction "he said it was wrong"'),
        _tool_result(),
        _said("Filed."),
    ]
    assert room.verdict(records)


def test_real_work_alone_still_owes_a_room():
    records = [_user("fix it"), _edit(), _tool_result(), _said("Done, tests pass.")]
    assert room.verdict(records)


def test_the_exit_the_reminder_prescribes_is_the_exit_the_room_lets_through():
    """The two gates share one command, so they cannot drift apart without this going red."""
    source = Path(promise_reminder.__file__).read_text(encoding="utf-8")
    prescribed = " ".join(HOLD_CLOSERS[0])
    line = next(ln for ln in source.splitlines() if prescribed in ln and "{first}" in ln)
    command = line.split("One line closes each: ", 1)[1].split(" --done", 1)[0]
    command = command.replace("{first}", "promise_explicit_future_abc")
    assert closes_a_hold(command + " --waiting-on aether")


def test_the_order_inside_the_turn_does_not_matter():
    records = [
        _user("fix it"),
        _edit(),
        _tool_result(),
        _bash(CLOSE),
        _tool_result(),
        _said("Done."),
    ]
    assert room.verdict(records)


def test_the_list_of_exits_is_exactly_the_one_the_reminder_prescribes():
    """Widening the exemption must be a deliberate edit here, not a quiet append."""
    assert HOLD_CLOSERS == (("divineos", "promise", "close"),)


def test_a_malformed_input_block_is_work_not_a_crash():
    garbled = {
        "type": "assistant",
        "message": {
            "content": [{"type": "tool_use", "name": "Bash", "input": "divineos promise close x"}]
        },
    }
    records = [_user("go"), garbled, _tool_result(), _said("Done.")]
    assert room.verdict(records)


def test_a_tool_call_with_no_command_is_work():
    no_input = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}
    records = [_user("go"), no_input, _tool_result(), _said("Done.")]
    assert room.verdict(records)
