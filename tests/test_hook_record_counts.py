"""Count what the harness itself recorded about each hook, from a session transcript.

The harness writes, for every hook that runs, an attachment of type hook_success,
hook_non_blocking_error, hook_blocking_error, hook_cancelled or hook_additional_context. A part cannot
write that record. This pins the pure counting: which outcome each type is, how a label and an event are
read, and that lines it could not read are COUNTED and not silently skipped (a counter that drops
unreadable lines reads as "fewer runs", which is a wrong answer that looks like a quiet one).

Measured 2026-11-15 on this seat's session: 95,228 records, 26,693 of them hook records.
"""

import json

import pytest

from divineos.core.hook_record_counts import count_hook_records, count_hook_records_in_file


def _line(type_, command="command hook 6", event="Stop", exit_code=0, **extra):
    att = {
        "type": type_,
        "command": command,
        "hookEvent": event,
        "hookName": f"{event}:x",
        "exitCode": exit_code,
    }
    att.update(extra)
    return json.dumps({"attachment": att})


def test_each_attachment_type_is_its_own_outcome_per_event_and_label():
    lines = [
        _line("hook_success"),
        _line("hook_success"),
        _line("hook_non_blocking_error", exit_code=1),
        _line("hook_blocking_error", exit_code=2),
        _line("hook_cancelled", exit_code=None),
        _line("hook_additional_context"),
    ]
    c = count_hook_records(lines)
    assert c.by_label[("Stop", "command hook 6")] == {
        "completed": 2,
        "errored": 1,
        "blocked": 1,
        "cancelled": 1,
        "spoke": 1,
    }
    assert c.hook_records == 6


def test_a_success_record_with_a_nonzero_exit_is_not_completed():
    c = count_hook_records([_line("hook_success", exit_code=3)])
    assert c.by_label[("Stop", "command hook 6")] == {"errored": 1}


def test_a_non_blocking_error_with_exit_zero_is_errored_never_completed():
    """Hook 13 exits 0 but its output is invalid JSON, so the harness files it as an error. Exit 0 is not success."""
    c = count_hook_records(
        [
            _line(
                "hook_non_blocking_error",
                command="command hook 13",
                event="PreToolUse",
                exit_code=0,
            )
        ]
        * 3
    )
    assert c.by_label[("PreToolUse", "command hook 13")] == {"errored": 3}


def test_a_success_record_with_no_exit_code_is_completed():
    rec = json.dumps(
        {"attachment": {"type": "hook_success", "command": "command hook 2", "hookEvent": "Stop"}}
    )
    assert count_hook_records([rec]).by_label[("Stop", "command hook 2")] == {"completed": 1}


def test_two_labels_and_two_events_stay_separate():
    c = count_hook_records(
        [
            _line("hook_success", command="command hook 1", event="Stop"),
            _line("hook_success", command="command hook 1", event="PreToolUse"),
            _line("hook_success", command="command hook 2", event="Stop"),
        ]
    )
    assert set(c.by_label) == {
        ("Stop", "command hook 1"),
        ("PreToolUse", "command hook 1"),
        ("Stop", "command hook 2"),
    }


def test_the_event_falls_back_to_the_start_of_the_hook_name():
    rec = json.dumps(
        {
            "attachment": {
                "type": "hook_success",
                "command": "command hook 4",
                "hookName": "PreToolUse:Bash",
            }
        }
    )
    assert ("PreToolUse", "command hook 4") in count_hook_records([rec]).by_label


def test_lines_that_cannot_be_read_are_counted_not_dropped():
    c = count_hook_records(["not json at all", _line("hook_success"), "", "{broken"])
    assert c.unparsed == 2  # a blank line is not an error; the two broken ones are
    assert c.hook_records == 1
    assert c.lines_read == 4


def test_the_outcome_counts_always_add_up_to_the_hook_records():
    """The one number a reader relies on: nothing counted twice and nothing lost between the two tallies."""
    lines = [
        _line("hook_success", command="command hook 1"),
        _line("hook_success", command="command hook 1", exit_code=7),
        _line("hook_non_blocking_error", command="command hook 2", exit_code=1),
        _line("hook_blocking_error", command="command hook 3", exit_code=None),
        _line("hook_cancelled", command="command hook 3", exit_code=None),
        _line("hook_additional_context", command="command hook 4", exit_code=None),
        _line("hook_additional_context", command="command hook 4", exit_code=None),
        "garbage",
        json.dumps({"type": "user"}),
    ]
    c = count_hook_records(lines)
    assert sum(sum(o.values()) for o in c.by_label.values()) == c.hook_records == 7
    assert c.unparsed == 1 and c.lines_read == 9


def test_records_that_are_not_hook_attachments_are_ignored_without_error():
    c = count_hook_records(
        [
            json.dumps({"type": "user", "message": "hi"}),
            json.dumps({"attachment": {"type": "queued_command"}}),
            json.dumps({"attachment": "not a dict"}),
            _line("hook_success"),
        ]
    )
    assert c.hook_records == 1
    assert c.unparsed == 0


def test_a_record_with_no_label_is_kept_under_a_visible_placeholder():
    rec = json.dumps({"attachment": {"type": "hook_success", "hookEvent": "Stop"}})
    assert count_hook_records([rec]).by_label[("Stop", "(no label)")] == {"completed": 1}


def test_empty_input_gives_empty_counts_and_zero_unparsed():
    c = count_hook_records([])
    assert c.by_label == {} and c.unparsed == 0 and c.hook_records == 0 and c.lines_read == 0


def test_a_file_is_read_line_by_line_and_a_missing_file_fails_loud(tmp_path):
    p = tmp_path / "session.jsonl"
    p.write_text(
        "\n".join([_line("hook_success"), _line("hook_blocking_error", exit_code=2)]) + "\n",
        encoding="utf-8",
    )
    c = count_hook_records_in_file(p)
    assert c.by_label[("Stop", "command hook 6")] == {"completed": 1, "blocked": 1}
    with pytest.raises(FileNotFoundError):
        count_hook_records_in_file(tmp_path / "missing.jsonl")
