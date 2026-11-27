"""The plain yes counts each message of his once (879, item B follow-up; Aether's cold read of b383a9358).

``his_message.py`` says his messages arrive with copies: a ``last-prompt`` bookmark the app rewrites (no id, no
time, anywhere in the file), a ``queue-operation`` enqueue (a time, no id), and a resumed session repeating
records by uuid. ``_conversation`` kept every one as an event. Measured read-only on my real transcripts: 36,396
events of his, of which 3,602 were dated messages and 32,778 were bookmark copies, about nine for every message
he typed. So the count of his later messages ran about nine times high, and a copy of an old yes rewritten after
my newest question looked like a reply to it. A bookmark is a copy of a dated record in the SAME file; a dated
record in an older file is a different message. Every test has a control.
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import pytest

from divineos.core import andrew_correction_tracker as act

WHY = "his words from the hard months were pain, not a task with a fix"
MEANING = "he answered my question about putting these rows on the shelf with a yes"

_made = itertools.count(1)
_uuids = itertools.count(1)


@pytest.fixture(autouse=True)
def _isolate_home(monkeypatch, tmp_path):
    monkeypatch.setattr(act, "divineos_home", lambda: tmp_path)
    yield


def _me(text: str) -> dict:
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _he(text: str, uuid: str | None = None) -> dict:
    """A dated record of his: an id and a time, as a real typed message has."""
    uid = uuid or f"u{next(_uuids)}"
    return {
        "type": "user",
        "uuid": uid,
        "timestamp": f"2026-11-27T10:00:{next(_uuids) % 60:02d}Z",
        "message": {"role": "user", "content": text},
    }


def _bookmark(text: str) -> dict:
    """The app's last-prompt copy: no id, no time."""
    return {"type": "last-prompt", "lastPrompt": text}


def _enqueued(text: str) -> dict:
    """The queue's copy: a time, no id."""
    return {
        "type": "queue-operation",
        "operation": "enqueue",
        "content": text,
        "timestamp": "2026-11-27T10:00:30Z",
    }


def _file(tmp_path: Path, name: str, *records: dict) -> Path:
    path = tmp_path / name
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return path


def _proposed() -> int:
    row = act.file_correction(f"a row of his words, number {next(_made)}, that I think is grief")
    assert act.propose_hold(row, WHY)
    return row


def _receipt(row: int) -> str:
    conn = act._conn()
    try:
        return conn.execute(
            "SELECT held_confirmed_by FROM andrew_corrections WHERE id = ?", (row,)
        ).fetchone()[0]
    finally:
        conn.close()


def _asking(row: int, tag: str) -> str:
    return f"I would like to put #{row} on the held shelf. Is that right? ({tag})"


def _his_events(*paths: Path) -> list[str]:
    return [e.text for e in act._conversation(list(paths)) if e.who == "he"]


def test_a_copy_of_an_old_yes_rewritten_after_my_newest_question_is_not_a_reply_to_it(tmp_path):
    row = _proposed()
    path = _file(
        tmp_path,
        "s.jsonl",
        _me(_asking(row, "old ask")),
        _he("yes please"),
        _me(_asking(row, "new ask")),
        _bookmark("yes please"),  # the app rewrote his old yes AFTER my newest question
    )
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, [path])
    assert moved == [row], refused
    receipt = _receipt(row)
    assert "old ask" in receipt and "new ask" not in receipt, "the yes answered the old question"
    assert "his messages since: 0" in receipt


def test_a_message_with_bookmark_copies_counts_once_in_his_messages_since(tmp_path):
    row = _proposed()
    path = _file(
        tmp_path,
        "s.jsonl",
        _me(_asking(row, "ask")),
        _he("yes please"),
        _he("ok go on"),
        _bookmark("ok go on"),
        _bookmark("ok go on"),
        _bookmark("ok go on"),
    )
    moved, _ = act.confirm_hold_plain([row], "yes please", MEANING, [path])
    assert moved == [row]
    assert "his messages since: 1" in _receipt(row), "one message, however often the app copied it"


def test_the_queue_copy_of_a_dated_message_is_dropped(tmp_path):
    path = _file(tmp_path, "s.jsonl", _he("ok go on"), _enqueued("ok go on"), _enqueued("ok go on"))
    assert _his_events(path) == ["ok go on"]


def test_a_record_repeated_by_id_in_a_resumed_session_counts_once(tmp_path):
    a = _file(tmp_path, "a.jsonl", _he("first thing", uuid="same-id"))
    b = _file(tmp_path, "b.jsonl", _he("first thing", uuid="same-id"), _he("a new thing"))
    assert _his_events(a, b) == ["first thing", "a new thing"]


def test_control_two_different_messages_with_the_same_words_but_different_ids_both_count(tmp_path):
    # He repeats himself on purpose and a repeat is signal: only the SAME record is a duplicate.
    path = _file(tmp_path, "s.jsonl", _he("yes please"), _he("yes please"))
    assert _his_events(path) == ["yes please", "yes please"]


def test_control_a_lone_bookmark_with_no_dated_copy_is_kept_once_so_a_crash_time_yes_still_counts(
    tmp_path,
):
    row = _proposed()
    path = _file(
        tmp_path,
        "s.jsonl",
        _me(_asking(row, "ask")),
        _bookmark("yes please"),
        _bookmark("yes please"),
        _bookmark("yes please"),
    )
    assert _his_events(path) == ["yes please"]
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, [path])
    assert moved == [row], refused


def test_a_dated_copy_in_an_older_file_does_not_hide_a_new_yes_that_exists_only_as_a_bookmark(
    tmp_path,
):
    # Schneier: matching by words across files would drop the NEW yes and keep the old pairing.
    row = _proposed()
    older = _file(tmp_path, "old.jsonl", _me(_asking(row, "older ask")), _he("yes please"))
    newer = _file(tmp_path, "new.jsonl", _me(_asking(row, "newer ask")), _bookmark("yes please"))
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, [older, newer])
    assert moved == [row], refused
    assert "newer ask" in _receipt(row) and "older ask" not in _receipt(row)


def test_words_are_compared_the_way_the_rest_of_the_module_squashes_them(tmp_path):
    path = _file(tmp_path, "s.jsonl", _he("Yes   please"), _bookmark("yes please"))
    assert len(_his_events(path)) == 1


def test_the_order_of_his_and_my_events_is_kept(tmp_path):
    path = _file(
        tmp_path, "s.jsonl", _me("one"), _he("two"), _bookmark("two"), _me("three"), _he("four")
    )
    order = [(e.who, e.text) for e in act._conversation([path])]
    assert order == [("me", "one"), ("he", "two"), ("me", "three"), ("he", "four")]


def test_a_real_sized_pile_of_copies_does_not_inflate_the_count(tmp_path):
    # Real shape, measured: about nine bookmark copies for each message he typed.
    row = _proposed()
    records = [_me(_asking(row, "ask")), _he("yes please")]
    for i in range(3):
        records.append(_he(f"another thing number {i}"))
        records += [_bookmark(f"another thing number {i}")] * 9
    path = _file(tmp_path, "s.jsonl", *records)
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, [path])
    assert moved == [row], refused  # three real messages after it, under the limit of five
    assert "his messages since: 3" in _receipt(row)
