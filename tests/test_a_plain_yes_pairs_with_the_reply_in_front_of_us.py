"""A plain yes pairs with the reply in front of us, never with one from an older session (879, item B).

``confirm_hold_plain`` keeps the LAST qualifying reply as "the most recent one". The default transcripts come
newest file first, and the conversation was built in that file order, so the current session sat first and the
oldest of the five sat last: the pairing chosen could be days old. Two separate causes, so two kinds of test:
the order (Pearl's two interventions), and a recency bound counted in his later messages, never in minutes. The
receipt now carries when I asked, when he answered, and how many of his messages came after. Every test with a
refusal has a control that passes. Aether's cold read held 879 on this.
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


@pytest.fixture(autouse=True)
def _isolate_home(monkeypatch, tmp_path):
    monkeypatch.setattr(act, "divineos_home", lambda: tmp_path)
    yield


def _me(text: str, when: str | None = None) -> dict:
    rec = {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}
    if when:
        rec["timestamp"] = when
    return rec


def _he(text: str, when: str | None = None) -> dict:
    rec = {"type": "user", "message": {"role": "user", "content": text}}
    if when:
        rec["timestamp"] = when
    return rec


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


def test_the_default_order_newest_file_first_pairs_with_the_newest_session(tmp_path, monkeypatch):
    row = _proposed()
    older = _file(tmp_path, "old.jsonl", _me(_asking(row, "older session")), _he("yes please"))
    newer = _file(tmp_path, "new.jsonl", _me(_asking(row, "this session")), _he("yes please"))
    # The real default order: newest first.
    monkeypatch.setattr(act, "_default_transcripts", lambda limit=5: [newer, older])
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING)
    assert moved == [row], refused
    receipt = _receipt(row)
    assert "this session" in receipt, "the pair must be the one in front of us"
    assert "older session" not in receipt


def test_control_a_caller_who_names_the_files_oldest_first_gets_them_in_that_order(tmp_path):
    row = _proposed()
    older = _file(tmp_path, "old.jsonl", _me(_asking(row, "older session")), _he("yes please"))
    newer = _file(tmp_path, "new.jsonl", _me(_asking(row, "this session")), _he("yes please"))
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, [older, newer])
    assert moved == [row], refused
    assert "this session" in _receipt(row)


def _after_the_reply(row: int, tmp_path: Path, later: int) -> list[Path]:
    records = [_me(_asking(row, "ask")), _he("yes please")]
    for i in range(later):
        records += [_me(f"on to something else, number {i}"), _he(f"ok number {i}")]
    return [_file(tmp_path, "s.jsonl", *records)]


def test_a_reply_with_more_of_his_messages_after_it_than_the_limit_is_refused(tmp_path):
    row = _proposed()
    paths = _after_the_reply(row, tmp_path, act.MAX_LATER_MESSAGES + 1)
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, paths)
    assert moved == [] and row in refused
    assert "messages" in refused[row] and "ask again" in refused[row]


def test_control_a_reply_with_exactly_the_limit_of_his_messages_after_it_still_pairs(tmp_path):
    row = _proposed()
    paths = _after_the_reply(row, tmp_path, act.MAX_LATER_MESSAGES)
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, paths)
    assert moved == [row], refused


def test_an_explicit_transcript_path_gets_no_exemption_from_the_bound(tmp_path):
    # Yudkowsky: the laziest way past a check is the escape hatch that already exists.
    row = _proposed()
    paths = _after_the_reply(row, tmp_path, act.MAX_LATER_MESSAGES + 3)
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, paths)
    assert moved == [] and row in refused


def test_his_silence_after_the_reply_does_not_make_it_stale(tmp_path):
    # The bound counts his messages, not the clock: a yes that is still the last thing he said is current.
    row = _proposed()
    paths = _after_the_reply(row, tmp_path, 0)
    moved, refused = act.confirm_hold_plain([row], "yes please", MEANING, paths)
    assert moved == [row], refused


def test_the_receipt_carries_both_times_and_how_many_of_his_messages_came_after(tmp_path):
    row = _proposed()
    path = _file(
        tmp_path,
        "s.jsonl",
        _me(_asking(row, "ask"), "2026-11-27T10:00:00Z"),
        _he("yes please", "2026-11-27T10:00:09Z"),
    )
    moved, _ = act.confirm_hold_plain([row], "yes please", MEANING, [path])
    assert moved == [row]
    receipt = _receipt(row)
    assert "asked_at: 2026-11-27T10:00:00Z" in receipt
    assert "he_said_at: 2026-11-27T10:00:09Z" in receipt
    assert "his messages since: 0" in receipt


def test_a_record_with_no_time_says_unknown_not_an_invented_time(tmp_path):
    row = _proposed()
    path = _file(tmp_path, "s.jsonl", _me(_asking(row, "ask")), _he("yes please"))
    moved, _ = act.confirm_hold_plain([row], "yes please", MEANING, [path])
    assert moved == [row]
    receipt = _receipt(row)
    assert "asked_at: unknown" in receipt and "he_said_at: unknown" in receipt


def test_the_existing_receipt_fields_keep_their_shape(tmp_path):
    row = _proposed()
    path = _file(tmp_path, "s.jsonl", _me(_asking(row, "ask")), _he("yes please"))
    act.confirm_hold_plain([row], "yes please", MEANING, [path])
    receipt = _receipt(row)
    for field in ("rows:", "asked:", "he said:", "quote:", "meant:"):
        assert field in receipt, field


def test_the_limit_is_a_named_number_with_a_review_after_use():
    assert isinstance(act.MAX_LATER_MESSAGES, int) and act.MAX_LATER_MESSAGES >= 1
