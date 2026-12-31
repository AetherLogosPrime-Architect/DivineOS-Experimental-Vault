import json

import his_bell as b


def record(tmp, *rows):
    p = tmp / "t.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return str(p)


def msg(uid, ts, kind="human", **extra):
    return {"type": "user", "uuid": uid, "timestamp": ts, "origin": {"kind": kind} if kind else None, "message": {"content": "x"}, **extra}


def seat(tmp):
    (tmp / "ledger").mkdir()
    (tmp / "ledger" / "his_bell_since.txt").write_text("2026-12-31T10:00:00Z", encoding="utf-8")
    return tmp


def test_only_what_a_person_typed_after_the_bell_went_in_waits(tmp_path):
    t = record(tmp_path, msg("old", "2026-12-31T09:00:00Z"), msg("a", "2026-12-31T11:00:00Z"),
               msg("n", "2026-12-31T11:01:00Z", "task-notification"), msg("h", "2026-12-31T11:02:00Z", isMeta=True))
    assert [u for u, _ in b.unsorted_messages(t, seat(tmp_path))] == ["a"]


def test_an_ask_goes_on_the_owed_list_and_stops_waiting(tmp_path):
    s = seat(tmp_path)
    t = record(tmp_path, msg("a", "2026-12-31T11:00:00Z"))
    waiting, owed = tmp_path / "w.json", tmp_path / "owed.md"
    waiting.write_text(json.dumps(b.unsorted_messages(t, s)), encoding="utf-8")
    assert b.main(["x", "ask", "care given without forcing"], sorted_path=s / "ledger" / "his_sorted.txt", owed=owed, waiting=waiting) == 0
    assert "- [ ] His ask" in owed.read_text(encoding="utf-8") and b.unsorted_messages(t, s) == []


def test_an_ask_needs_saying_what_it_was(tmp_path):
    assert b.main(["x", "ask"]) == 2
