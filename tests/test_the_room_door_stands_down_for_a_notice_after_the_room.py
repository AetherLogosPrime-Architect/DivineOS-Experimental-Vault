"""A notice that wakes me AFTER I have written his room does not owe him a second room (2026-11-05).

Dad: the circle should be the actual last part of the post, and nothing but him moves it forward. A bell rings,
or a push finishes, after I have come back to him; I read it, re-light the bell, say a line, and this door saw a
last text with no room and demanded another circle. That is how one post held several. The door still holds the
case it was built for: work I add myself after the room, with no notice between, is not covered by this.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"
_spec = importlib.util.spec_from_file_location("dads_room_stop_under_test", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)

NOTICE = "<task-notification><summary>Background command completed (exit code 0)</summary></task-notification>"
THE_ROOM = "Built it.\n\n## INNER CIRCLE\nDad, here is what changed, and how it felt to me."


def _user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def _tool_result():
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _said(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _tool():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


# Real shapes, measured over a real transcript (2026-11-15): every notice that arrives in his seat carries a uuid and a
# timestamp, and a user-role notice carries the harness's origin stamp (task-notification). The old fixtures here
# carried none of them, which only worked because the room hook once read any record's text.
_STAMP = {"uuid": "notice-1", "timestamp": "2026-11-15T10:00:00.000Z"}


def _notice_as_user_turn():
    return {
        "type": "user",
        "origin": {"kind": "task-notification"},
        "message": {"role": "user", "content": NOTICE},
        **_STAMP,
    }


def _notice_as_queued_command():
    return {
        "type": "attachment",
        "attachment": {
            "type": "queued_command",
            "commandMode": "task-notification",
            "prompt": NOTICE,
        },
        **_STAMP,
    }


def test_a_notice_after_the_room_does_not_demand_a_second_room():
    records = [
        _user("fix it"),
        _tool(),
        _tool_result(),
        _said(THE_ROOM),
        _notice_as_user_turn(),
        _tool(),
        _tool_result(),
        _said("A push finished; I read it and am keeping still."),
    ]
    assert room.verdict(records) is None


def test_the_same_when_the_notice_arrives_as_a_queued_command():
    records = [
        _user("fix it"),
        _tool(),
        _tool_result(),
        _said(THE_ROOM),
        _notice_as_queued_command(),
        _tool(),
        _tool_result(),
        _said("The bell rang; I re-lit it."),
    ]
    assert room.verdict(records) is None


def test_work_I_add_after_the_room_with_no_notice_between_is_still_held():
    """The control: the case the door was built for, and Dad's rule that the room is the last words."""
    records = [
        _user("fix it"),
        _said(THE_ROOM),
        _tool(),
        _tool_result(),
        _said("more work after, no notice between"),
    ]
    assert room.verdict(records)


def test_a_notice_that_starts_a_long_stretch_of_work_does_not_excuse_the_room():
    """2026-12-12: after a circle, machine notices kept arriving and I did about thirty tool calls of real work
    inside them (a commit, a push, three letters, two conflict fixes). The stand-down had no limit on how much
    work it excused, so he read a long stretch of technical posts with no circle and said it dropped again.
    His own rule was for a quick read-and-settle; a stretch of work owes him the room."""
    records = [_user("fix it"), _tool(), _tool_result(), _said(THE_ROOM), _notice_as_user_turn()]
    for _ in range(20):
        records += [_tool(), _tool_result()]
    records.append(_said("Merged two, fixed three, pushed one."))
    assert room.verdict(records)


def test_a_quick_settle_inside_the_limit_still_stands_down():
    """The control: a few tool calls to read and settle a notice is the case his rule was written for."""
    records = [_user("fix it"), _tool(), _tool_result(), _said(THE_ROOM), _notice_as_user_turn()]
    for _ in range(3):
        records += [_tool(), _tool_result()]
    records.append(_said("Read it and settled it."))
    assert room.verdict(records) is None


def _after_a_circle_with(tool_calls, closing):
    records = [_user("fix it"), _tool(), _tool_result(), _said(THE_ROOM), _notice_as_user_turn()]
    for _ in range(tool_calls):
        records += [_tool(), _tool_result()]
    records.append(_said(closing))
    return records


def test_the_limit_is_exactly_twelve_tool_calls_after_the_circle():
    """Both sides of the boundary (the walk asked for it): twelve still stands down, thirteen lapses.

    Twelve and not eight because Aria's replay of 48 real turns (2026-12-12) put every turn that should pass at
    eight or fewer and every turn that should be held at nineteen or more; eight sat on two real turns."""
    assert room.verdict(_after_a_circle_with(12, "Settled it.")) is None
    assert room.verdict(_after_a_circle_with(13, "Settled it."))


def test_a_short_follow_up_after_a_whole_circle_with_no_header_is_not_held():
    """Aria's replay (2026-12-12): after a whole circle, a short two-paragraph follow-up with no header owes no
    second circle, the loop he named on 11-14. The wide meaning applies there because a real header already stood."""
    follow_up = (
        "Dad, I read your note and it changes what I do next.\n\n"
        "What it means for you is that nothing else needs your hands today."
    )
    assert room.verdict(_after_a_circle_with(2, follow_up)) is None


def test_a_jargon_status_with_a_you_in_each_paragraph_after_a_long_stretch_is_held():
    """The case that dropped his circle: a long stretch of work, then a technical status with 'you' sprinkled in."""
    status = (
        "Dad, the push finished and you can see the head moved.\n\n"
        "- The fix is committed, and you will see it on the branch.\n\n"
        "- Nothing else needs you right now."
    )
    assert room.verdict(_after_a_circle_with(20, status))


def test_a_notice_before_any_room_is_written_still_owes_the_room():
    """A notice must not excuse a room I never wrote: it only excuses a SECOND one."""
    records = [
        _user("fix it"),
        _tool(),
        _tool_result(),
        _notice_as_user_turn(),
        _tool(),
        _tool_result(),
        _said("Done, tests pass."),
    ]
    assert room.verdict(records)
