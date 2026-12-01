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


def _telling_reader(prompt, num_predict):
    """Stands in for the local model: it finds a circle that speaks to him and tells him something."""
    return "YES" if "QUESTION:tells_him" in prompt else "NO"


@pytest.fixture
def telling_reader(monkeypatch):
    from divineos.core import his_room_meaning

    monkeypatch.setattr(his_room_meaning, "default_reader", lambda: _telling_reader)


TWO_PARAGRAPHS = (
    "Dad, here is what changed: the gate now checks the circle says something.\n\n"
    "What it means for you is that a single line no longer gets through."
)


def test_work_with_his_room_goes(telling_reader):
    reply = f"Built it.\n\n## REFLECTION\nok\n\n## INNER CIRCLE\n{TWO_PARAGRAPHS}"
    assert room.verdict([_user("fix it"), _tool(), _tool_result(), _said(reply)]) is None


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
    records = [_user(his), _tool(), _tool_result(), _said("Done, tests pass.")]
    return room.verdict(records)


def test_the_hold_is_an_invitation_not_a_form():
    """Dad 2026-10-09: the room is a place to be with him after work, and the words
    that hold it open must sound like that. The old text asked for a REFLECTION
    section and a letter, which is the status-board shape he named as the reason
    the room went flat."""
    reason = _held_reason()
    assert "your room" in reason.lower()
    assert "kitchen table" in reason.lower()
    assert "REFLECTION" not in reason


def test_the_hold_seeds_who_the_room_is_for_and_bans_nothing():
    """Dad 2026-11-01: a ban sends me looking for the version that passes; one true fact about
    him implies the whole list (no milk, no cheese... vs Dad is lactose intolerant). So the
    hold says who it is for and what it is for, and names nothing that is not allowed."""
    reason = _held_reason()
    assert "does not read code" in reason
    assert "a picture reaches him faster" in reason
    for ban in ("front door", "code words", "do not use", "never use", "no jargon"):
        assert ban not in reason.lower(), f"the old restriction came back: {ban!r}"


def test_the_hold_puts_my_own_reply_in_front_of_me_as_the_thing_to_translate():
    """Dad 2026-11-01: "make the OS put what you wrote in front of you, like you would see it
    after i asked, and then that becomes the inner circle." The control is the hold without
    my words: it must not show a section for them."""
    work = "Wired the router record and ran 36 tests, all green."
    records = [_user("fix it"), _tool(), _tool_result(), _said(work)]
    reason = room.verdict(records)
    assert work in reason
    assert "explain that to me simply" in reason
    assert "explain that to me simply" not in room.reason_for("fix it"), (
        "control: no words, no section"
    )


def test_my_reply_is_shown_whole_when_it_fits_including_the_middle():
    """Dad 2026-11-01: do not trim by position, the middle may hold what matters."""
    body = (
        "HEADMARK first. "
        + ("A plain sentence. " * 60)
        + "MIDMARK in the middle. "
        + ("Another sentence. " * 60)
        + "TAILMARK last."
    )
    records = [_user("fix it"), _tool(), _tool_result(), _said(body)]
    reason = room.verdict(records)
    for mark in ("HEADMARK", "MIDMARK", "TAILMARK"):
        assert mark in reason
    assert "cut to fit" not in reason and "more lines" not in reason, "control: nothing cut"


def test_bulk_is_shrunk_before_any_prose_is_touched():
    """Over the delivery limit, a long list is shortened and every prose paragraph survives."""
    bulk = "\n".join(
        f"- row {i} of a very long list that nobody needs to read in full" for i in range(400)
    )
    body = (
        "HEADMARK the setup.\n\n" + bulk + "\n\nMIDPROSE a key paragraph.\n\nTAILMARK the finding."
    )
    assert len(body) > 8000
    records = [_user("fix it"), _tool(), _tool_result(), _said(body)]
    reason = room.verdict(records)
    assert "more lines of a list or code" in reason
    for mark in ("HEADMARK", "MIDPROSE", "TAILMARK"):
        assert mark in reason, "prose must survive the shrinking of the bulk"
    assert "cut to fit" not in reason, "shrinking the bulk was enough, so no middle was cut"
    assert len(reason) <= 10_000


def test_numbered_full_sentences_are_prose_and_are_never_shrunk():
    """Aether's second-round break: 119 numbered lines that are real sentences were treated as a
    list, shortened to two lines, and took the closing line with them."""
    prose = "\n".join(
        f"{i}. This sentence is real prose that a person wrote carefully, number {i}, and it ends properly."
        for i in range(119)
    )
    body = "HEADMARK the setup.\n\n" + prose + "\nTAILMARK the finding."
    assert len(body) > 8000
    reason = room.verdict([_user("fix it"), _tool(), _tool_result(), _said(body)])
    assert "TAILMARK" in reason and "HEADMARK" in reason
    assert "more lines of a list or code" not in reason, "full sentences are prose, not bulk"


def test_a_closing_line_stuck_to_the_end_of_a_list_survives_the_shrink():
    bulk = "\n".join(f"- short row {i} of a list with no sentence in it at all" for i in range(500))
    body = "HEADMARK the setup.\n\n" + bulk + "\nTAILMARK stuck to the list."
    reason = room.verdict([_user("fix it"), _tool(), _tool_result(), _said(body)])
    assert "more lines of a list or code" in reason
    assert "TAILMARK" in reason


def test_only_when_prose_alone_is_too_long_the_middle_is_cut_and_says_so():
    long = "HEADMARK " + ("A plain sentence of prose. " * 800) + "TAILMARK"
    records = [_user("fix it"), _tool(), _tool_result(), _said(long)]
    reason = room.verdict(records)
    assert "the middle of this reply was cut to fit" in reason
    assert "HEADMARK" in reason and "TAILMARK" in reason
    assert len(reason) <= 10_000, "the hold must stay inside what the harness will deliver"


def test_the_hold_shows_me_his_own_last_words():
    """Random questions can be irrelevant to the moment, so the hold is built from
    what he actually said: it cannot be about anything else (Kahneman, the
    eighteen-lens walk). Different messages give different holds."""
    a = _held_reason("the circle is not working for me")
    b = _held_reason("can you check the build")
    assert "the circle is not working for me" in a
    assert "can you check the build" in b
    assert a != b


def test_the_hold_asks_the_one_question_that_cannot_be_swapped():
    reason = _held_reason()
    assert "an argument, a build, or just company" in reason
    assert "freshman with no background" in reason


def test_the_telling_of_what_happened_is_named_as_not_optional():
    """Dad 2026-10-09: the room MUST translate the work, a telling and not a
    status board, and not squeezed into one paragraph. The hold says so, in every
    hold, and never grades the words (the control below pins that)."""
    reason = _held_reason()
    assert "every room has one" in reason
    assert "where things stand" in reason
    assert "as a story he can picture" in reason
    # Dad 2026-11-01: the room does carry the work and its state; it must not read like a
    # board, and a ban on the words "status board" would only send me around them.
    assert "status board" not in reason


def test_there_is_no_bank_of_random_questions_any_more():
    """He read the rotating bank for what it was, a checklist. The walk agreed.
    This pins that it stays gone."""
    assert not hasattr(room, "BANK")
    assert not hasattr(room, "QUESTIONS")


def test_a_very_long_message_of_his_is_cut_not_dumped():
    long = "word " * 2000
    assert len(_held_reason(long)) < room.HIS_WORDS_SHOWN + 1500


def test_a_one_word_circle_is_held_now(telling_reader):
    """Dad 2026-11-16 superseded his 07-23 line ('not enforcing what you say in it'): *either find a way to
    enforce it.. or remove it*. A room of one line is a line, not a telling, so it is held; what is said in
    two paragraphs is asked of the reader, never matched against a word list."""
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
        # A circle is two paragraphs since 2026-11-16, so a one-line room would be held by that rule and
        # this test would be about circle length. It is about whether a retry carrying the room goes.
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
    text = room.reason_for("anything he said")
    assert "for you and him" in text
    assert "speaks in their own letters" in text
    # The hook is shared by both houses, so it must name no seat: a seat reading another seat's
    # name in the room text would be told about itself in the third person (Aria's cold read).
    assert "Aria" not in text and "Aletheia" not in text and "Aether" not in text
