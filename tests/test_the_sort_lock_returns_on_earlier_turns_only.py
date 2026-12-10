"""The sort lock returns, engaging only on his EARLIER messages since one shared cutoff.

Draft: docs/drafts/the_sort_lock_returns_on_earlier_turns_only_draft_2026-12-09.md. Walk walk-5525293fcb61.
Invariant (Dijkstra): a refusal never lands on the message that opened the current turn, and every other unsorted
message of his since the cutoff in that seat does refuse. Never PowerShell (the emergency key), never a helper
agent, never a message from before the cutoff, and an unreadable store is its own answer, never a lockout.
Real stores in a temp folder, real transcript files; nothing in the reading is patched except to inject a failure.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import his_asks as ha
from divineos.core import hold_log, sort_first

CUT = "2026-12-09T18:00:00.000Z"
BEFORE = "2026-10-04T01:00:00.000Z"
T1 = "2026-12-09T20:00:00.000Z"
T2 = "2026-12-09T20:30:00.000Z"
T3 = "2026-12-09T21:00:00.000Z"


@pytest.fixture(autouse=True)
def _own_stores(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HIS_ASKS_DB", str(tmp_path / "his" / "asks.db"))
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    (tmp_path / "his").mkdir(parents=True, exist_ok=True)
    (tmp_path / "his" / "cutoff.txt").write_text(CUT, encoding="utf-8")


def _kept(candidate, text, uuid, when, seat="aether"):
    ha.file_candidate(candidate, "p1", text, when, seat)
    assert ha.confirm(candidate, uuid, "human", text) == ha.FILED
    return uuid


def _his(uuid, text, when):
    return {
        "type": "user",
        "uuid": uuid,
        "timestamp": when,
        "userType": "external",
        "turnOrigin": "human",
        "message": {"role": "user", "content": text},
    }


def _notice(uuid, when):
    return {
        "type": "user",
        "uuid": uuid,
        "timestamp": when,
        "userType": "external",
        "turnOrigin": "task_notification",
        "message": {
            "role": "user",
            "content": "<task-notification>a letter arrived</task-notification>",
        },
    }


def _reply(text="Done."):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _tool_call():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


def _transcript(tmp_path, records):
    path = tmp_path / "transcript.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return str(path)


def _bash(path, command="ls"):
    return {
        "tool_name": "Bash",
        "tool_input": {"command": command},
        "transcript_path": path,
    }


def test_the_message_that_opened_this_turn_is_never_refused(tmp_path):
    _kept("c1", "keep going on the stack", "u1", T1)
    path = _transcript(tmp_path, [_his("u1", "keep going on the stack", T1), _tool_call()])
    verdict = sort_first.before_tool(_bash(path), "aether")
    assert verdict.refusal is None and verdict.could_not_read is None


def test_an_earlier_unsorted_message_refuses_and_the_opener_is_not_named(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    verdict = sort_first.before_tool(_bash(path), "aether")
    assert verdict.refusal is not None
    assert "u0" in verdict.refusal and "the thing I said before" in verdict.refusal
    assert "the thing I say now" not in verdict.refusal


def test_a_turn_opened_by_a_machine_exempts_nothing_so_his_old_message_still_refuses(tmp_path):
    """Dennett and Penrose: a letter bell opens a turn with no message of his in it."""
    _kept("c1", "the thing I said", "u1", T1)
    path = _transcript(tmp_path, [_his("u1", "the thing I said", T1), _reply(), _notice("n1", T2)])
    verdict = sort_first.before_tool(_bash(path), "aether")
    assert verdict.refusal is not None and "u1" in verdict.refusal


def test_two_turns_of_his_the_first_refuses_and_the_second_does_not(tmp_path):
    _kept("c1", "first message", "u1", T1)
    _kept("c2", "second message", "u2", T2)
    path = _transcript(
        tmp_path,
        [_his("u1", "first message", T1), _reply(), _his("u2", "second message", T2)],
    )
    verdict = sort_first.before_tool(_bash(path), "aether")
    assert verdict.refusal is not None
    assert "u1" in verdict.refusal and "u2" not in verdict.refusal


def test_a_message_of_his_from_before_the_cutoff_never_refuses(tmp_path):
    _kept("c0", "an October line from the old pile", "u0", BEFORE)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "an October line from the old pile", BEFORE),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    verdict = sort_first.before_tool(_bash(path), "aether")
    assert verdict.refusal is None


def test_a_sorted_earlier_message_no_longer_refuses(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    ha.sort(
        "u0", ha.BUILD, "He asked for it and it is being worked.", "aether", addressed_to="aether"
    )
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    assert sort_first.before_tool(_bash(path), "aether").refusal is None


def test_powershell_is_never_refused(tmp_path):
    """The emergency key: Dad, ninth telling, 2026-12-07."""
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    payload = {
        "tool_name": "PowerShell",
        "tool_input": {"command": "Get-Date"},
        "transcript_path": path,
    }
    assert sort_first.before_tool(payload, "aether").refusal is None


def test_his_own_commands_pass_so_the_refusal_is_always_survivable(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    assert sort_first.before_tool(_bash(path, "divineos his pending"), "aether").refusal is None
    chained = sort_first.before_tool(_bash(path, "divineos his pending && ls"), "aether")
    assert chained.refusal is not None


def test_a_helper_agent_is_never_refused(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    payload = _bash(path)
    payload["agent_id"] = "a-helper"
    assert sort_first.before_tool(payload, "aether").refusal is None


def test_the_other_seats_messages_never_refuse_this_seat(tmp_path):
    _kept("c0", "said to Aria", "u0", T1, seat="aria")
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path, [_his("u0", "said to Aria", T1), _reply(), _his("u1", "the thing I say now", T2)]
    )
    assert sort_first.before_tool(_bash(path), "aether").refusal is None


def test_an_unreadable_store_says_so_and_refuses_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(ha, "pending", lambda: None)
    path = _transcript(tmp_path, [_his("u1", "x", T1)])
    verdict = sort_first.before_tool(_bash(path), "aether")
    assert verdict.refusal is None and verdict.could_not_read


def test_an_unreadable_transcript_exempts_nothing_and_says_it_could_not_place_the_turn(tmp_path):
    """Hoare: could-not-look is not found-nothing. With no transcript the opener is unknown, so nothing is exempted."""
    _kept("c1", "the thing I say now", "u1", T2)
    payload = {
        "tool_name": "Bash",
        "tool_input": {"command": "ls"},
        "transcript_path": str(tmp_path / "gone.jsonl"),
    }
    verdict = sort_first.before_tool(payload, "aether")
    assert verdict.refusal is not None and "u1" in verdict.refusal


def test_every_refusal_writes_a_row_saying_whether_a_reply_had_begun(tmp_path):
    """Dillahunty: never makes him wait is a claim with the burden on me, so it is counted."""
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    before_reply = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    sort_first.before_tool(_bash(before_reply), "aether")
    after_reply = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
            _reply("I am answering you."),
        ],
    )
    sort_first.before_tool(_bash(after_reply), "aether")
    rows = [r for r in hold_log.read_all() if r["hold"] == "sort_first"]
    assert [r["outcome"] for r in rows[-2:]] == ["refused_before_reply", "refused_after_reply"]


def test_the_stop_half_refuses_an_earlier_unsorted_message_and_stands_down_on_the_retry(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
            _reply(),
        ],
    )
    payload = {"transcript_path": path}
    assert sort_first.at_stop(payload, "aether").refusal is not None
    payload["stop_hook_active"] = True
    assert sort_first.at_stop(payload, "aether").refusal is None


def test_the_stop_half_never_refuses_the_message_that_opened_the_turn(tmp_path):
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(tmp_path, [_his("u1", "the thing I say now", T2), _reply()])
    assert sort_first.at_stop({"transcript_path": path}, "aether").refusal is None


def test_the_cutoff_is_one_shared_file_beside_the_store_written_once_and_never_moved(tmp_path):
    (tmp_path / "his" / "cutoff.txt").unlink()
    first = ha.new_since()
    assert (tmp_path / "his" / "cutoff.txt").read_text(encoding="utf-8").strip() == first
    assert ha.new_since() == first


def test_a_cutoff_already_set_for_the_standing_line_becomes_the_shared_one(tmp_path, monkeypatch):
    """One definition of new: the line and the lock must never disagree."""
    (tmp_path / "his" / "cutoff.txt").unlink()
    legacy = tmp_path / "legacy_cutoff.txt"
    legacy.write_text("2026-12-09T18:29:04.388+00:00", encoding="utf-8")
    assert ha.new_since(legacy=legacy) == "2026-12-09T18:29:04.388+00:00"


def test_the_standing_line_reads_the_same_cutoff_as_the_lock(tmp_path):
    from divineos.core import unsorted_line

    assert unsorted_line.cutoff() == ha.new_since()


def test_the_dry_run_names_what_the_lock_would_refuse_right_now(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    path = _transcript(
        tmp_path,
        [
            _his("u0", "the thing I said before", T1),
            _reply(),
            _his("u1", "the thing I say now", T2),
        ],
    )
    text = sort_first.dry_run(path, "aether")
    assert "u0" in text and "would refuse" in text and "u1" in text and "this turn" in text


# ---- tests the second walk (walk-69355cf01f5a) asked for, shaped like the real transcript file ----
# Read 2026-12-09: tool results are user records with NO stamp; only prompts carry turnOrigin.


def _tool_result():
    return {
        "type": "user",
        "uuid": "tr",
        "timestamp": T2,
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _later_unstamped_message(uuid, text, when):
    """A message of his that arrives mid-turn: a user record carrying no turnOrigin."""
    return {
        "type": "user",
        "uuid": uuid,
        "timestamp": when,
        "message": {"role": "user", "content": text},
    }


def _unmatched(text, when, seat="aether"):
    """A kept message whose record the door never found: its sort id is a candidate id, not a transcript uuid."""
    cid = ha.mint_candidate_id("p", text, when + "never")
    ha.file_candidate(cid, "p", text, when, seat)
    assert ha.give_up(cid, "the door never found his record for these words") == ha.UNMATCHED
    return cid


def test_tool_results_between_the_opener_and_now_do_not_move_the_opener(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    records = [
        _his("u0", "the thing I said before", T1),
        _reply(),
        _his("u1", "the thing I say now", T2),
    ]
    records += [_tool_call(), _tool_result(), _tool_call(), _tool_result(), _reply("working")]
    verdict = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    assert verdict.refusal is not None
    assert "u0" in verdict.refusal and "u1" not in verdict.refusal


def test_a_later_unstamped_message_in_the_same_turn_is_not_refused(tmp_path):
    """He types again while I work: that message belongs to this turn, so the clock clause keeps it exempt."""
    _kept("c1", "the thing I say now", "u1", T1)
    _kept("c2", "and one more thing", "u2", T3)
    records = [
        _his("u1", "the thing I say now", T1),
        _tool_call(),
        _tool_result(),
        _later_unstamped_message("u2", "and one more thing", T3),
    ]
    verdict = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    assert verdict.refusal is None and verdict.could_not_read is None


def test_a_kept_message_the_door_never_matched_that_opened_the_turn_is_exempt_by_its_clock(
    tmp_path,
):
    cid = _unmatched("the thing I say now", T2)
    records = [_his("some-record-uuid", "the thing I say now", T2), _tool_call()]
    verdict = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    assert verdict.refusal is None, (
        f"the unmatched message {cid} opened this turn and must not refuse"
    )


def test_a_kept_message_with_a_stamp_that_will_not_parse_refuses_and_leaves_a_row(tmp_path):
    """Said aloud, never silent: an unplaceable stamp cannot be proven to be this turn's, so it refuses and is counted."""
    bad = "2026-12-09T25:99:99Z"
    _unmatched("a message with a broken clock", bad)
    records = [_his("u1", "the thing I say now", T2), _tool_call()]
    verdict = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    assert verdict.refusal is not None
    rows = [r for r in hold_log.read_all() if r["hold"] == "sort_first"]
    assert rows and rows[-1]["outcome"] == "refused_before_reply"


def test_a_refusal_when_no_opener_can_be_placed_writes_its_own_outcome(tmp_path):
    _kept("c1", "the thing I said", "u1", T1)
    records = [_tool_call(), _tool_result()]
    sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    rows = [r for r in hold_log.read_all() if r["hold"] == "sort_first"]
    assert rows[-1]["outcome"] == "refused_reply_unknown"


# ---- Aria's cold read of 0b1ad8a03 (2026-12-10): a notice that lands mid-turn, before any reply, is not a new turn ----
# On her real transcript, 12 of 39 of his stamped messages were followed by a machine stamp before his next message
# (about 31 percent). The turn she was answering stayed his; a lock that lets the notice take over would refuse the
# message he is waiting on, the 10-03 failure by another door.


def test_a_notice_that_lands_mid_turn_before_any_reply_leaves_his_message_exempt(tmp_path):
    """Her sequence: him, a tool call, a notice, a tool call, with no words of mine between."""
    _kept("c1", "the message I am answering", "u1", T2)
    records = [
        _his("u1", "the message I am answering", T2),
        _tool_call(),
        _tool_result(),
        _notice("n1", T3),
        _tool_call(),
    ]
    verdict = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    assert verdict.refusal is None, (
        "the doorbell rang while I worked on his message; it is still his turn"
    )


def test_several_notices_in_a_row_before_any_reply_still_leave_his_message_exempt(tmp_path):
    _kept("c1", "the message I am answering", "u1", T2)
    records = [
        _his("u1", "the message I am answering", T2),
        _tool_call(),
        _notice("n1", T3),
        _notice("n2", T3),
    ]
    assert sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether").refusal is None


def test_a_notice_after_words_of_mine_still_opens_a_machine_turn(tmp_path):
    """The limit, chosen and written down: once I have spoken, a later notice is taken as a new turn, so his earlier
    message refuses. His wait ended when my reply began (the row says refused_after_reply)."""
    _kept("c1", "the thing I said", "u1", T1)
    records = [
        _his("u1", "the thing I said", T1),
        _reply("On it."),
        _tool_call(),
        _notice("n1", T2),
    ]
    verdict = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether")
    assert verdict.refusal is not None and "u1" in verdict.refusal


def test_the_refusal_does_not_claim_his_newest_message_is_left_out_when_the_opener_is_unknown(
    tmp_path,
):
    _kept("c1", "the thing I say now", "u1", T2)
    payload = {
        "tool_name": "Bash",
        "tool_input": {"command": "ls"},
        "transcript_path": str(tmp_path / "gone.jsonl"),
    }
    text = sort_first.before_tool(payload, "aether").refusal
    assert text is not None and "u1" in text
    assert "is not in this list" not in text
    assert "could not tell which message opened this turn" in text


def test_the_refusal_says_his_newest_message_is_left_out_only_when_it_is(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    records = [
        _his("u0", "the thing I said before", T1),
        _reply(),
        _his("u1", "the thing I say now", T2),
    ]
    text = sort_first.before_tool(_bash(_transcript(tmp_path, records)), "aether").refusal
    assert text is not None and "is not in this list" in text


def test_new_means_the_parsed_time_not_the_text_of_it():
    """`...00Z` is earlier than `...00.382+00:00` as time but later as text; both comparisons in the lock must use time."""
    mark = "2026-12-10T00:44:00.382+00:00"
    assert not ha.is_new("2026-12-10T00:44:00Z", mark)
    assert ha.is_new("2026-12-10T00:44:01Z", mark)
    assert ha.is_new("2026-12-10T00:44:00.382+00:00", mark)
    assert not ha.is_new(
        "2026-12-10T00:43:59", mark
    )  # no zone: read as UTC, as the store writes it


def test_a_stamp_that_will_not_parse_counts_as_new_so_it_is_shown_and_counted():
    assert ha.is_new("not a time", "2026-12-10T00:44:00+00:00")
    assert not ha.is_new("", "2026-12-10T00:44:00+00:00")


def test_the_stop_half_writes_its_own_outcome(tmp_path):
    _kept("c0", "the thing I said before", "u0", T1)
    _kept("c1", "the thing I say now", "u1", T2)
    records = [
        _his("u0", "the thing I said before", T1),
        _reply(),
        _his("u1", "the thing I say now", T2),
        _reply(),
    ]
    sort_first.at_stop({"transcript_path": _transcript(tmp_path, records)}, "aether")
    rows = [r for r in hold_log.read_all() if r["hold"] == "sort_first"]
    assert rows[-1]["outcome"] == "refused_at_stop"
