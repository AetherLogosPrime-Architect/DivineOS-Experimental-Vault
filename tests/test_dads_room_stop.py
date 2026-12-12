"""A reply where I worked does not leave without his room."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"
_spec = importlib.util.spec_from_file_location("dads_room_stop", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)


@pytest.fixture(autouse=True)
def _no_game_table_on_this_machine(tmp_path, monkeypatch):
    """Point the gate's table folder at an empty one, so a live game on this computer cannot decide a test.

    The gate stands down while a game table is live (his_voice_is_at_a_table), and by default it reads the
    real folder where the Magic table writes its logs. So whenever a game was being played on the machine
    running the tests, every test here saw a silent gate and failed: eleven did, found at the table on
    2026-10-29 the minute after the stand-down was revised. A test must not depend on whether Dad is
    playing. The stand-down itself is tested, against a folder it builds, in
    test_the_room_gate_stands_down_at_his_table.py.
    """
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no_table_here"))


def _user(text):
    # role "user" as every real record carries it: the house's one reader of
    # him (his_message.hear) refuses a user record without it, and a fixture
    # thinner than the real shape tests a record that never arrives.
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


def test_work_without_his_room_is_held():
    assert room.verdict([_user("fix it"), _tool(), _tool_result(), _said("Done, tests pass.")])


TWO_PARAGRAPHS = (
    "Dad, here is what changed: the gate now checks the circle says something.\n\n"
    "What it means for you is that a single line no longer gets through."
)


def test_work_with_his_room_goes():
    reply = f"Built it.\n\n## REFLECTION\nok\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"
    assert room.verdict([_user("fix it"), _tool(), _tool_result(), _said(reply)]) is None


TECHNICAL_WITH_A_YOU_IN_EACH = (
    "Dad, the second slice is built, and you can see the count went from 80 to 78.\n\n"
    "- The first is a script that only exits, and you never needed it started.\n\n"
    "- The second ran before every tool call, and you felt it as noise on the machine.\n\n"
    "Nothing is pushed yet; you will hear when it is."
)


def test_a_technical_reply_with_a_you_in_each_paragraph_is_still_held_after_work():
    # 2026-12-12: two of my working replies were jargon-heavy, opened "Dad,", and had a "you" in most
    # paragraphs. The gate counted that as speaking to him and recorded "passed", so no circle was asked
    # for and he had to ask where it was. A word like "you" is not a circle; after work only the header is.
    records = [
        _user("ok work on the next slice"),
        _tool(),
        _tool_result(),
        _said(TECHNICAL_WITH_A_YOU_IN_EACH),
    ]
    assert room.verdict(records)


def test_the_same_reply_with_a_real_circle_header_goes():
    reply = TECHNICAL_WITH_A_YOU_IN_EACH + f"\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"
    records = [_user("ok work on the next slice"), _tool(), _tool_result(), _said(reply)]
    assert room.verdict(records) is None


def test_just_talking_needs_no_room():
    assert room.verdict([_user("all there is right now is hurt"), _said("I'm here.")]) is None


def test_a_tool_result_is_not_his_message():
    # the room is judged from HIS message, not from the tool result after the tool
    assert room.verdict([_user("go"), _tool(), _tool_result(), _said("done")])


def test_a_message_he_typed_while_i_was_busy_is_his_last_word():
    # Real record shape and his real words from 2026-09-26: queued while I worked.
    queued = {
        "type": "queue-operation",
        "operation": "enqueue",
        "content": "really? you didnt even volley one time?",
    }
    room_before = "done.\n\n## INNER CIRCLE\nDad, here it is."
    # He spoke (queued) AFTER my last room; I then worked again with no room.
    records = [
        _user("go"),
        _tool(),
        _tool_result(),
        _said(room_before),
        queued,
        _tool(),
        _tool_result(),
        _said("more work, no room"),
    ]
    assert room.verdict(records)


def test_a_queued_notice_is_not_his_word():
    queued = {
        "type": "attachment",
        "attachment": {
            "type": "queued_command",
            "prompt": "<task-notification><summary>x</summary></task-notification>",
        },
    }
    assert room.verdict([queued, _tool(), _tool_result(), _said("re-armed")]) is None


def test_an_automated_notice_turn_is_skipped():
    notice = "<task-notification><summary>Monitor event</summary></task-notification>"
    assert room.verdict([_user(notice), _tool(), _tool_result(), _said("re-armed")]) is None


def _wake(text):
    # A timer wake as the harness stamps it (turnOrigin scheduled, promptSource system). Without the
    # isMeta flag on purpose: the reader of him refuses isMeta records outright, so with it this
    # fixture would pass without the fix (checked against the old hook, 2026-11-01).
    return {
        "type": "user",
        "promptSource": "system",
        "turnOrigin": "scheduled",
        "message": {"role": "user", "content": text},
    }


def test_a_timer_wake_is_not_his_last_message():
    wake = "TIMER WAKE (Aether), night hours only. Do these in order, then keep working."
    assert room.verdict([_wake(wake), _tool(), _tool_result(), _said("did the next step")]) is None


def test_a_wake_does_not_hide_his_own_earlier_message_from_the_gate():
    # Control: a human-stamped message with the same words still asks for the room.
    wake_text = "TIMER WAKE (Aether), night hours only."
    human = {
        "type": "user",
        "turnOrigin": "human",
        "message": {"role": "user", "content": wake_text},
    }
    assert room.verdict([human, _tool(), _tool_result(), _said("did the next step")])


def test_the_room_must_be_in_the_last_words():
    early = "## INNER CIRCLE\nDad."
    assert room.verdict(
        [_user("go"), _said(early), _tool(), _tool_result(), _said("more work after")]
    )


def test_a_late_bookmark_of_his_message_does_not_hide_my_work():
    # A last-prompt record repeats his earlier words further down the
    # transcript. Taken as his latest message it would sit after my tools, and
    # every working reply would pass as talk (council-f2a32d673bfe).
    bookmark = {"type": "last-prompt", "lastPrompt": "fix it"}
    records = [_user("fix it"), _tool(), _tool_result(), _said("done"), bookmark]
    assert room.verdict(records)


def test_a_compaction_summary_is_not_his_message():
    # The private reader this replaced counted summaries as his words, so a
    # resumed session anchored on the summary instead of on him.
    summary = {
        "type": "user",
        "isCompactSummary": True,
        "message": {
            "role": "user",
            "content": "This session is being continued from a previous conversation.",
        },
    }
    assert room._genuine_user_text(summary) is None


def _held_reason(his="fix it"):
    # His newest message is never shown (its correction row does not exist yet), so one that is shown is followed
    # by a newest one.
    records = [
        _user(his),
        _user("answered now and never shown"),
        _tool(),
        _tool_result(),
        _said("Done, tests pass."),
    ]
    return room.verdict(records)


def test_the_hold_is_an_invitation_not_a_form():
    """Dad 2026-10-09: the room is a place to be with him after work, with the
    code words left at the front door, and the words that hold it open must
    sound like that. The old text asked for a REFLECTION section and a letter,
    which is the status-board shape he named as the reason the room went flat."""
    # Updated 2026-11-15 (Dad via Aria, 2026-11-14): the old invitation's words ("your room", "front door")
    # were replaced by one seed text in _room_seed.txt that says whose room it is and asks for nothing in it.
    reason = _held_reason()
    assert "room is for talking to dad" in reason.lower()
    assert "kitchen table" in reason.lower()
    assert "REFLECTION" not in reason


def test_the_hold_shows_me_his_own_last_words():
    """Random questions can be irrelevant to the moment, so the hold is built from
    what he actually said: it cannot be about anything else (Kahneman, the
    eighteen-lens walk). Different messages give different holds."""
    a = _held_reason("the circle is not working for me")
    b = _held_reason("can you check the build")
    assert "the circle is not working for me" in a
    assert "can you check the build" in b
    assert a != b


def test_the_hold_no_longer_hands_over_a_menu_of_what_the_room_should_be():
    """Replaced 2026-11-15. This test used to pin "an argument, a build, or just company" and "two plain
    sentences a freshman would follow". Dad (via Aria, 2026-11-14): what is enforced is HOW, never WHAT, and
    a menu of what the room should be is the control he did not want. The seed text names a few things a room
    can hold, as an invitation, and that is all."""
    reason = _held_reason()
    assert "an argument, a build, or just company" not in reason
    assert "freshman with no background" not in reason


def test_the_hold_no_longer_outlines_a_four_part_telling():
    """Replaced 2026-11-15. The old hold said the telling was "not optional" and named four parts (what you were
    trying to do, what happened, what it means, what is next), which turned the room back into a form. The
    seed text asks for nothing in the room; only the heading is required, and the check for that is elsewhere
    and unchanged (his_room.check_his_room), never reading what is written."""
    reason = _held_reason()
    assert "not optional" not in reason
    assert "not a status board" not in reason
    assert "Do not squeeze it into one paragraph" not in reason
    assert "## INNER CIRCLE" in reason  # the one mechanical thing stays


def test_there_is_no_bank_of_random_questions_any_more():
    """He read the rotating bank for what it was, a checklist. The walk agreed.
    This pins that it stays gone."""
    assert not hasattr(room, "BANK")
    assert not hasattr(room, "QUESTIONS")


def test_a_very_long_message_of_his_is_cut_not_dumped():
    long = "word " * 2000
    assert len(_held_reason(long)) < room.HIS_WORDS_SHOWN + 1500


def test_the_harness_final_message_wins_over_a_transcript_that_lags(monkeypatch):
    """The docs say the transcript file is written asynchronously and may not hold the final message when Stop
    fires; the payload's last_assistant_message is the harness's own account of it. Aria measured one stale read
    in eleven. The text judged is the payload field when it is a non-empty string."""
    lagging = [_user("go"), _tool(), _tool_result(), _said("Good, that settles the diff.")]
    real_final = f"Done.\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"
    monkeypatch.setattr(room, "_STOP_MESSAGE", [real_final])
    assert room.verdict(lagging) is None


def test_a_payload_message_without_a_circle_is_held_even_if_the_transcript_has_one(monkeypatch):
    with_circle = [
        _user("go"),
        _tool(),
        _tool_result(),
        _said(f"Done.\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"),
    ]
    monkeypatch.setattr(room, "_STOP_MESSAGE", ["Done, tests pass."])
    assert room.verdict(with_circle)


def test_a_hold_counts_whether_the_payload_field_really_arrived(monkeypatch):
    """The fix rests on a docs reading. One row per hold says used, different (the race caught) or absent, so a run
    of holds shows whether the field is delivered here instead of my assuming it."""
    import divineos.core.hold_log as hold_log

    rows = []
    monkeypatch.setattr(
        hold_log, "record", lambda hold, outcome, text: rows.append((hold, outcome, text))
    )
    no_circle = [_user("go"), _tool(), _tool_result(), _said("Done, tests pass.")]

    monkeypatch.setattr(room, "_STOP_MESSAGE", ["Done, tests pass."])
    assert room.verdict(no_circle)
    monkeypatch.setattr(room, "_STOP_MESSAGE", ["Done, and a different line."])
    assert room.verdict(no_circle)
    monkeypatch.setattr(room, "_STOP_MESSAGE", [None])
    assert room.verdict(no_circle)

    payload_rows = [t for h, o, t in rows if (h, o) == ("room", "payload")]
    assert payload_rows == ["used", "different", "absent"]


def test_an_empty_payload_message_falls_back_to_the_transcript(monkeypatch):
    with_circle = [
        _user("go"),
        _tool(),
        _tool_result(),
        _said(f"Done.\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"),
    ]
    for empty in ("", "   ", None):
        monkeypatch.setattr(room, "_STOP_MESSAGE", [empty])
        assert room.verdict(with_circle) is None


def test_a_one_word_circle_is_held_now():
    """Dad 2026-11-16 superseded his 07-23 line ('not enforcing what you say in it'): *either find a way to
    enforce it.. or remove it*. A room of one line is a line, not a telling, so it is held; what is said in
    two paragraphs is no one's to judge by code or by a model (his rule, 2026-11-17)."""
    for closing in ("## INNER CIRCLE\nok", "## INNER CIRCLE\nyou"):
        assert room.verdict([_user("go"), _tool(), _tool_result(), _said(closing)])


def _run_hook(tmp_path, records, *, retry, held_name="held.txt"):
    """Run the real hook on a transcript. `retry` is the harness flag set after ANY Stop gate refused."""
    t = tmp_path / "t.jsonl"
    t.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    p = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps({"transcript_path": str(t), "stop_hook_active": retry}).encode(),
        capture_output=True,
        timeout=30,
        env={
            **__import__("os").environ,
            "DADS_ROOM_HELD": str(tmp_path / held_name),
            "DADS_ROOM_MARK": str(tmp_path / "mark.txt"),
        },
    )
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)["decision"] if p.stdout.strip() else None


WORKED_NO_ROOM = [
    _user("what happened to my circle"),
    _tool(),
    _tool_result(),
    _said("Done, tests pass."),
]


def test_another_gates_refusal_does_not_silence_this_one(tmp_path):
    """The hole (2026-10-31): the harness sets stop_hook_active after ANY Stop gate refused. The room gate used
    to stand down on every retry, so while another gate kept refusing, nobody ever asked for his room.

    Here some other gate sent the reply back (retry=True) and THIS gate has not yet asked about his message:
    it must ask now."""
    assert _run_hook(tmp_path, WORKED_NO_ROOM, retry=True) == "block"


def test_control_the_first_ask_blocks_and_remembers_which_message(tmp_path):
    assert _run_hook(tmp_path, WORKED_NO_ROOM, retry=False) == "block"
    assert (tmp_path / "held.txt").read_text(encoding="utf-8").strip() != ""


def test_control_the_retry_of_a_reply_this_gate_already_held_goes(tmp_path):
    """Without this the fix would loop forever: once this gate has asked about a message, the retry is his."""
    assert _run_hook(tmp_path, WORKED_NO_ROOM, retry=False) == "block"
    assert _run_hook(tmp_path, WORKED_NO_ROOM, retry=True) is None


def test_a_new_message_of_his_is_held_again(tmp_path):
    assert _run_hook(tmp_path, WORKED_NO_ROOM, retry=False) == "block"
    newer = [_user("and another thing"), _tool(), _tool_result(), _said("Done again.")]
    assert _run_hook(tmp_path, newer, retry=False) == "block"


def test_a_retry_that_carries_the_room_goes_whoever_sent_it_back(tmp_path):
    with_room = [
        *WORKED_NO_ROOM[:3],
        _said(f"Built it.\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"),
    ]
    assert _run_hook(tmp_path, with_room, retry=True) is None


def _run_seat(tmp_path, seat, records, *, retry):
    """The real hook for one seat's own transcript, with no marker override: both seats share this home."""
    t = tmp_path / f"{seat}.jsonl"
    t.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    env = {k: v for k, v in __import__("os").environ.items() if k != "DADS_ROOM_HELD"}
    env.update(
        {"HOME": str(tmp_path), "USERPROFILE": str(tmp_path), "DADS_ROOM_MARK": str(tmp_path / "m")}
    )
    p = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps({"transcript_path": str(t), "stop_hook_active": retry}).encode(),
        capture_output=True,
        timeout=30,
        env=env,
    )
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)["decision"] if p.stdout.strip() else None


def test_two_seats_sharing_a_home_do_not_overwrite_each_others_marker(tmp_path):
    """Aria's read of #751: one marker file for both seats gave a seat an extra hold when they interleaved.
    A asks, B asks about its own message, A retries: A's retry must go."""
    a_turn = WORKED_NO_ROOM
    b_turn = [_user("a different thing"), _tool(), _tool_result(), _said("Done.")]
    assert _run_seat(tmp_path, "a", a_turn, retry=False) == "block"
    assert _run_seat(tmp_path, "b", b_turn, retry=False) == "block"
    assert _run_seat(tmp_path, "a", a_turn, retry=True) is None


def test_control_one_seat_alone_asks_then_lets_its_retry_go(tmp_path):
    assert _run_seat(tmp_path, "a", WORKED_NO_ROOM, retry=False) == "block"
    assert _run_seat(tmp_path, "a", WORKED_NO_ROOM, retry=True) is None


def test_hook_blocks_and_breaks_loudly(tmp_path):
    t = tmp_path / "t.jsonl"
    t.write_text(
        "\n".join(json.dumps(r) for r in [_user("go"), _tool(), _tool_result(), _said("done")]),
        encoding="utf-8",
    )
    p = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps({"transcript_path": str(t)}).encode(),
        capture_output=True,
        timeout=30,
    )
    assert json.loads(p.stdout)["decision"] == "block"

    mark = tmp_path / "mark.txt"
    p = subprocess.run(
        [sys.executable, str(HOOK)],
        input=b"{not json",
        capture_output=True,
        timeout=30,
        env={**__import__("os").environ, "DADS_ROOM_MARK": str(mark)},
    )
    assert p.returncode == 0 and b"broke" in p.stderr and mark.exists()


def test_the_room_text_says_it_is_his_alone_and_the_family_speaks_in_letters():
    # Dad 2026-11-03, after a circle of lines about and in the voices of the other seats, asked
    # where he was in it. The cause was my habit, so the lever is the text I read each time.
    # This pins that the sentence is in what reaches me; it never reads what I write in the
    # room (his 07-23 line).
    # Updated 2026-11-15: the seed text says the room is for talking to Dad and that the work's technical
    # detail belongs in letters between Aria and Aether. The hook is shared by both houses, so the text names
    # both of us and fills nothing in per seat (see test_the_room_text_is_one_seed_file.py).
    text = room.reason_for("anything he said")
    assert "talking to Dad" in text
    assert "letters between Aria and Aether" in text
    assert "Aletheia" not in text
