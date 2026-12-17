"""The warden reads the log. Stumble shapes are real lines from 2026-09-26."""

from divineos.core import reflection_room as room

REFUSAL = (
    "PreToolUse:Edit hook error: [bash .claude/hooks/work-item-doorman.sh]: \n"
    "THE BUILD FLOW DOORMAN -- the front of the flow"
)


def _his(text):
    # A real record carries the role; the one reader of his words requires it (his_message.hear).
    return {"type": "user", "message": {"role": "user", "content": text}}


def _queued(text):
    return {"type": "last-prompt", "lastPrompt": text}


def _tool(name="Bash"):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name}]}}


def _error(text):
    return {
        "type": "user",
        "message": {"content": [{"type": "tool_result", "is_error": True, "content": text}]},
    }


def _say(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def test_a_refusal_is_gathered_by_the_hook_that_refused():
    worked, stumbles, _ = room.this_turn([_his("fix the door please"), _tool(), _error(REFUSAL)])
    assert worked and [s.key for s in stumbles] == ["refused by work-item-doorman.sh"]


def test_a_routed_doorman_is_named_not_the_router_it_lives_in():
    # Real shape, 2026-09-26: the heredoc refusal arrives through the router.
    routed = (
        "PreToolUse:Bash hook error: [bash .claude/hooks/doorbell-pre-tool-use.sh]: "
        "BLOCKED by heredoc_escape: HEREDOC-ESCAPE DOORMAN - this Bash call writes a file"
    )
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(routed)])
    assert [s.token for s in stumbles] == ["heredoc_escape"]


def test_a_crash_is_named_by_its_exception_not_its_exit_code():
    crash = (
        'Exit code 1\nTraceback (most recent call last):\n  File "x.py", line 3, in <module>\n'
        "    print(v[5])\nIndexError: list index out of range"
    )
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(crash)])
    assert [s.token for s in stumbles] == ["indexerror"]


def test_a_stumble_answered_in_an_earlier_reply_this_turn_is_not_asked_again():
    # Aether, 'the room asks twice', 2026-09-26.
    earlier = "## REFLECTION\nwork-item-doorman stopped me. fixed by structure: flow first\n## INNER CIRCLE\nDad"
    later = "letter answered\n## REFLECTION\nnothing new\n## INNER CIRCLE\nDad"
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(REFUSAL)])
    assert room.taken_up(earlier + "\n\n" + later, stumbles)


def test_a_repeated_queued_message_does_not_move_the_start_past_the_stumbles():
    # 2026-09-26: 'last-prompt' repeats his queued message through the turn.
    recs = [_queued("fix the door"), _tool(), _error(REFUSAL), _queued("fix the door"), _tool()]
    _, stumbles, _ = room.this_turn(recs)
    assert len(stumbles) == 1


def _stamped(text, n, kind="human"):
    """A message the harness stamped as arriving in his seat: its own id, a time and an origin (his_message.arrival)."""
    return {
        "type": "user",
        "uuid": f"u{n}",
        "timestamp": f"2026-12-14T10:{n:02d}:00Z",
        "promptId": f"p{n}",
        "origin": {"kind": kind},
        "message": {"role": "user", "content": text},
    }


def _queued_attachment(text, n, kind="human"):
    return {
        "type": "attachment",
        "uuid": f"q{n}",
        "timestamp": f"2026-12-14T10:{n:02d}:30Z",
        "attachment": {"type": "queued_command", "prompt": text, "origin": {"kind": kind}},
    }


def test_two_stamped_messages_with_the_same_words_are_two_turns():
    """2026-12-14: Dad typed 'proceed' forty-two times. The start was found by comparing words, so the run merged into
    one turn and every reply carried the stumbles of the whole run. The harness stamps each arrival with its own id;
    a repeat is signal (his_message.py). A refusal before his second 'proceed' belongs to the first turn."""
    recs = [_stamped("proceed", 1), _tool(), _error(REFUSAL), _stamped("proceed", 2), _tool()]
    _, stumbles, _ = room.this_turn(recs)
    assert stumbles == []


def test_the_second_of_two_identical_stamped_messages_owns_its_own_stumble():
    recs = [
        _stamped("proceed", 1),
        _tool(),
        _error(REFUSAL),
        _stamped("proceed", 2),
        _tool(),
        _error(REFUSAL),
    ]
    _, stumbles, _ = room.this_turn(recs)
    assert len(stumbles) == 1


def test_a_bookmark_copy_after_a_stamped_message_keeps_that_message_as_the_start():
    """The control for the new start: the harness re-writes the message as a bookmark through the turn, and the
    stumbles between the real message and the copy must stay in the turn."""
    recs = [_stamped("fix the door", 1), _tool(), _error(REFUSAL), _queued("fix the door"), _tool()]
    _, stumbles, _ = room.this_turn(recs)
    assert len(stumbles) == 1


def test_a_notice_stamped_as_not_his_does_not_start_a_turn():
    notice = _stamped("a background task finished", 3, kind="task-notification")
    recs = [_stamped("fix the door", 1), _tool(), _error(REFUSAL), notice, _tool()]
    _, stumbles, _ = room.this_turn(recs)
    assert len(stumbles) == 1


def test_a_message_he_typed_while_i_worked_starts_a_turn():
    recs = [
        _stamped("first", 1),
        _tool(),
        _error(REFUSAL),
        _queued_attachment("second", 2),
        _tool(),
    ]
    _, stumbles, _ = room.this_turn(recs)
    assert stumbles == []


def test_a_log_with_no_stamp_keeps_the_old_reading():
    """The fallback: an older log has only bookmark copies; they are still read as one message (the 2026-09-26 case)."""
    recs = [_queued("fix the door"), _tool(), _error(REFUSAL), _queued("fix the door"), _tool()]
    _, stumbles, _ = room.this_turn(recs)
    assert len(stumbles) == 1


def test_a_reflection_that_takes_each_stumble_up_passes():
    reply = "work\n\n## REFLECTION\nThe work-item-doorman stopped me.\nfixed by structure: search runs first\n\n## INNER CIRCLE\nDad"
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(REFUSAL)])
    assert room.taken_up(reply, stumbles)


def test_a_generic_ending_that_names_no_stumble_is_held():
    # Aether, station four: five 'owed: fix it' lines cleared five stumbles.
    reply = "work\n## REFLECTION\nowed: fix it\nowed: fix it\n## INNER CIRCLE\nDad"
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(REFUSAL)])
    assert not room.taken_up(reply, stumbles)


def test_a_bare_exit_1_probe_is_not_a_stumble():
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error("Exit code 1")])
    assert stumbles == []


# A read closed on purpose is not a failure (carried 2026-12-17 from Aether's 3756af748). In one session 85
# results opened "Exit code 120" or "Exit code 141" and every one was a command piped into head or tail that did
# its job: 141 is the process killed by the closed pipe, 120 is Python failing to flush at exit into one.
# A real crash still shows its traceback and is still counted.
def test_exit_141_with_normal_output_is_a_closed_pipe_not_a_stumble():
    out = "Exit code 141\n[~] No goals closed.\r\n8ec88f2a7 Patch five for Aria"
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(out)])
    assert stumbles == []


def test_exit_120_with_normal_output_is_a_closed_pipe_not_a_stumble():
    out = "Exit code 120\n  [ask] stored-data retrieval\r\n\r\n=== 18 results for 'x' ==="
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(out)])
    assert stumbles == []


def test_exit_120_with_a_traceback_is_still_a_stumble():
    crash = (
        'Exit code 120\nTraceback (most recent call last):\n  File "x.py", line 3, in <module>\n'
        "    print(v[5])\nIndexError: list index out of range"
    )
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(crash)])
    assert [s.token for s in stumbles] == ["indexerror"]


def test_other_exit_codes_are_still_stumbles():
    for code in (2, 127, 128, 130):
        _, stumbles, _ = room.this_turn(
            [_his("go"), _tool(), _error(f"Exit code {code}\nsomething")]
        )
        assert len(stumbles) == 1, code


def test_a_code_that_only_starts_like_a_closed_pipe_is_still_a_stumble():
    """Knuth's boundary: the code is read as a whole number, so 1410 and 12 are not 141 and 120."""
    for code in (1410, 12, 1200):
        _, stumbles, _ = room.this_turn(
            [_his("go"), _tool(), _error(f"Exit code {code}\nordinary output")]
        )
        assert len(stumbles) == 1, code


def test_a_reflection_that_skips_a_stumble_is_held():
    reply = "work\n\n## REFLECTION\nAll went well.\n\n## INNER CIRCLE\nDad"
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(REFUSAL)])
    assert not room.taken_up(reply, stumbles)
    assert "work-item-doorman.sh" in room.hold_reason(stumbles)


def test_owed_lines_are_read_only_from_the_reflection():
    reply = "owed: not this one\n## REFLECTION\nowed: bring the alive-check over\n## INNER CIRCLE\nowed: nor this"
    assert room.owed_lines(reply) == ["bring the alive-check over"]


def test_the_latest_reflection_is_the_one_read():
    # 2026-09-26: an older reply's room was read instead of this one's.
    reply = (
        "old\n## REFLECTION\nnothing\n## INNER CIRCLE\nDad\n\n"
        "new\n## REFLECTION\nowed: read the exit status too\n## INNER CIRCLE\nDad"
    )
    assert room.owed_lines(reply) == ["read the exit status too"]


def test_the_rooms_own_hold_is_not_a_stumble():
    recs = [
        _his("go"),
        _tool(),
        {
            "type": "user",
            "message": {
                "role": "user",
                "content": "Stop hook feedback:\n" + room.ROOM_MARK + ". held",
            },
        },
    ]
    _, stumbles, _ = room.this_turn(recs)
    assert stumbles == []


def test_the_hold_names_only_what_is_still_unanswered():
    # Aether 2026-09-27: held with six, five answered earlier; all six were listed.
    earlier = "## REFLECTION\nwork-item-doorman stopped me. fixed by structure: flow first\n## INNER CIRCLE\nDad"
    crash = "Exit code 1\nTraceback (most recent call last):\nIndexError: list index out of range"
    _, stumbles, _ = room.this_turn([_his("go"), _tool(), _error(REFUSAL), _error(crash)])
    assert [s.token for s in room.still_open(earlier, stumbles)] == ["indexerror"]


def test_talking_with_no_tools_is_never_held():
    worked, _, _ = room.this_turn([_his("how was your day"), _say("lovely")])
    assert not worked


def test_the_hold_no_longer_calls_itself_a_warden_but_still_knows_its_old_words():
    from divineos.core import reflection_room as rr

    assert "WARDEN" not in rr.ROOM_MARK
    assert rr.OLD_ROOM_MARK == "THE WARDEN READS THE LOG"
    text = rr.hold_reason([rr.Stumble("x", 1, "e")])
    assert text.startswith(rr.ROOM_MARK) and "WARDEN" not in text
