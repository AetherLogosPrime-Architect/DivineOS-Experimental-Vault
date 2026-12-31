"""Tests for bell_guard.py's letter check: a letter to me that no tool call of mine has named is held, bell or no bell."""
import json
import pathlib
import time

import bell_guard as bg
import pytest


@pytest.fixture(autouse=True)
def _the_maps_reminder_only_where_it_is_the_subject(request, monkeypatch):
    """The maps reminder speaks from five to nine, so every other test here went red at that hour on a temporary
    seat that has no maps record (found 2026-12-30 05:00, the first morning it was live)."""
    if "maps" not in request.node.name:
        monkeypatch.setattr(bg, "maps_overdue", lambda seat, now: None)


@pytest.fixture(autouse=True)
def _no_real_seat(tmp_path, monkeypatch):
    monkeypatch.setattr(bg, "SEAT", tmp_path / "empty_seat")
    monkeypatch.setattr(bg, "MEMORY", tmp_path / "empty_memory")

NOW = time.time()


def letters(tmp, *names, age=60.0):
    d = pathlib.Path(tmp) / "letters"; d.mkdir(exist_ok=True)
    for n in names:
        f = d / n; f.write_text("x", encoding="utf-8")
        import os; os.utime(f, (NOW - age, NOW - age))
    return d


def transcript(tmp, *, called=(), result_only=(), text_only=()):
    lines = []
    for n in called:
        lines.append({"message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": "C:/x/letters/" + n}}]}})
    for n in result_only:
        lines.append({"message": {"content": [{"type": "tool_result", "content": "listing: " + n}]}})
    for n in text_only:
        lines.append({"message": {"content": [{"type": "text", "text": "I will read " + n}]}})
    p = pathlib.Path(tmp) / "t.jsonl"; p.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
    return str(p)


A = "aria-to-aletheia-2026-12-22-hello.md"
B = "aether-to-aletheia-2026-12-22-hi.md"


def test_a_letter_no_tool_call_named_is_held(tmp_path):
    d = letters(tmp_path, A); t = transcript(tmp_path)
    assert bg.unopened_letters(d, t, NOW) == [A]


def test_a_read_of_it_clears_it(tmp_path):
    d = letters(tmp_path, A, B); t = transcript(tmp_path, called=[A])
    assert bg.unopened_letters(d, t, NOW) == [B]


def test_a_name_only_in_a_listing_or_my_own_words_does_not_count(tmp_path):
    d = letters(tmp_path, A); t = transcript(tmp_path, result_only=[A], text_only=[A])
    assert bg.unopened_letters(d, t, NOW) == [A]


def test_only_letters_to_me_and_only_recent_ones(tmp_path):
    d = letters(tmp_path, "aletheia-to-aria-2026-12-22-x.md", "aria-to-aether-2026-12-22-y.md")
    old = letters(tmp_path, "aria-to-aletheia-2026-12-01-old.md", age=40 * 3600)
    assert bg.unopened_letters(d, transcript(tmp_path), NOW) == []


def test_could_not_look_is_none_not_nothing(tmp_path):
    assert bg.unopened_letters(tmp_path / "no_such_dir", str(tmp_path / "t"), NOW) == []   # glob over a missing folder: nothing
    d = letters(tmp_path, A)
    assert bg.unopened_letters(d, str(tmp_path / "missing.jsonl"), NOW) is None


def test_decide_holds_with_a_fresh_heartbeat_when_a_letter_is_unopened(tmp_path, monkeypatch):
    d = letters(tmp_path, A); t = transcript(tmp_path)
    beat = tmp_path / "beat"; beat.write_text("x"); monkeypatch.setattr(bg, "BEAT", beat)
    out = bg.decide({"transcript_path": t}, now=NOW, letters_dir=d)
    assert out and A in out and "Read it now" in out


def test_decide_lets_go_when_every_letter_is_opened_and_the_bell_is_fresh(tmp_path, monkeypatch):
    d = letters(tmp_path, A); t = transcript(tmp_path, called=[A])
    beat = tmp_path / "beat"; beat.write_text("x"); monkeypatch.setattr(bg, "BEAT", beat)
    assert bg.decide({"transcript_path": t}, now=NOW, letters_dir=d) is None


def test_it_never_holds_twice(tmp_path):
    d = letters(tmp_path, A); t = transcript(tmp_path)
    assert bg.decide({"transcript_path": t, "stop_hook_active": True}, now=NOW, letters_dir=d) is None


def test_no_transcript_in_the_payload_is_the_old_behaviour(tmp_path, monkeypatch):
    beat = tmp_path / "beat"; beat.write_text("x"); monkeypatch.setattr(bg, "BEAT", beat)
    assert bg.decide({}, now=NOW, letters_dir=letters(tmp_path, A)) is None


def test_a_transcript_i_cannot_read_does_not_hold_me(tmp_path, monkeypatch, capsys):
    d = letters(tmp_path, A)
    beat = tmp_path / "beat"; beat.write_text("x"); monkeypatch.setattr(bg, "BEAT", beat)
    assert bg.decide({"transcript_path": str(tmp_path / "gone.jsonl")}, now=NOW, letters_dir=d) is None
    assert "could not check" in capsys.readouterr().err


# --- the writing only I can do is brought to me (2026-12-23) ---
def seat_with(tmp, **ages):
    """ages: seconds old, for handoff, log, faults, receipt; a name left out does not exist."""
    import os
    s = tmp / "seat"; (s / "ledger" / "receipts").mkdir(parents=True)
    places = {"handoff": s / "HANDOFF.md", "log": s / "ledger" / "review_log.md", "faults": s / "ledger" / "faults.md",
              "receipt": s / "ledger" / "receipts" / "PR-1.md"}
    for name, age in ages.items():
        places[name].write_text("x", encoding="utf-8"); os.utime(places[name], (NOW - age, NOW - age))
    (s / "INFLIGHT.md").write_text("x", encoding="utf-8"); os.utime(s / "INFLIGHT.md", (NOW, NOW))
    return s


def none_sent(tmp):
    d = tmp / "letters"; d.mkdir(exist_ok=True); return d


def test_a_handoff_far_behind_a_verdict_is_brought_to_me(tmp_path):
    s = seat_with(tmp_path, handoff=7200, log=60)
    out = bg.behind_on_writing(s, none_sent(tmp_path))
    assert len(out) == 1 and "HANDOFF.md" in out[0]


def test_a_fault_row_or_a_sent_letter_counts_as_work(tmp_path):
    s = seat_with(tmp_path, handoff=7200, log=7300, faults=60)
    assert bg.behind_on_writing(s, none_sent(tmp_path))
    s2 = seat_with(tmp_path / "b", handoff=7200, log=7300) if (tmp_path / "b").mkdir() is None else None
    d = letters(tmp_path / "b", "aletheia-to-aria-2026-12-23-x.md", age=60)
    assert bg.behind_on_writing(s2, d)


def test_a_little_behind_is_left_alone(tmp_path):
    s = seat_with(tmp_path, handoff=1800, log=60)
    assert bg.behind_on_writing(s, none_sent(tmp_path)) == []


def test_a_receipt_with_no_verdict_after_it_is_brought_to_me(tmp_path):
    s = seat_with(tmp_path, handoff=60, log=7200, receipt=300)
    out = bg.behind_on_writing(s, none_sent(tmp_path))
    assert len(out) == 1 and "no verdict is logged" in out[0]


def test_a_receipt_logged_after_is_quiet(tmp_path):
    s = seat_with(tmp_path, handoff=60, log=120, receipt=300)
    assert bg.behind_on_writing(s, none_sent(tmp_path)) == []


def test_missing_files_do_not_hold_me(tmp_path):
    assert bg.behind_on_writing(tmp_path / "nowhere", none_sent(tmp_path)) == []


def test_decide_brings_the_writing_even_with_a_fresh_bell_and_only_once(tmp_path, monkeypatch):
    s = seat_with(tmp_path, handoff=7200, log=60)
    beat = tmp_path / "beat"; beat.write_text("x"); monkeypatch.setattr(bg, "BEAT", beat)
    out = bg.decide({}, now=NOW, letters_dir=none_sent(tmp_path), seat=s)
    assert out and "fallen behind" in out
    assert bg.decide({"stop_hook_active": True}, now=NOW, letters_dir=none_sent(tmp_path), seat=s) is None


def test_a_note_with_no_questions_is_brought_to_me(tmp_path):
    s = seat_with(tmp_path, handoff=60)
    (s / "notes").mkdir(); (s / "notes" / "07_new.md").write_text("x", encoding="utf-8"); (s / "notes" / "00_INDEX.md").write_text("x", encoding="utf-8")
    mem = tmp_path / "mem"; mem.mkdir(); (mem / "MEMORY.md").write_text("x", encoding="utf-8"); (mem / "a-thing.md").write_text("x", encoding="utf-8")
    (s / "QUESTIONS.json").write_text('{"a-thing.md": ["q"]}', encoding="utf-8")
    out = bg.behind_on_writing(s, none_sent(tmp_path), memory=mem)
    assert len(out) == 1 and "07_new.md" in out[0] and "a-thing.md" not in out[0] and "00_INDEX" not in out[0]
    (s / "QUESTIONS.json").write_text('{"a-thing.md": ["q"], "07_new.md": ["q"]}', encoding="utf-8")
    assert bg.behind_on_writing(s, none_sent(tmp_path), memory=mem) == []


def test_no_question_file_is_quiet(tmp_path):
    s = seat_with(tmp_path, handoff=60); (s / "notes").mkdir(); (s / "notes" / "07_new.md").write_text("x", encoding="utf-8")
    assert bg.behind_on_writing(s, none_sent(tmp_path), memory=tmp_path / "none") == []


def _woke(path, text, *after):
    rows = [{"type": "attachment", "attachment": {"type": "hook_success", "hookEvent": "SessionStart", "content": text}}]
    rows += [{"message": {"content": [{"type": "tool_use", "input": {"file_path": a}}]}} for a in after]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return str(path)


TRIMMED = "<persisted-output>\nOutput too large (15.2KB). Full output saved to: C:\\x\\tool-results\\hook-ab-12-stdout.txt\nPreview"


def test_a_trimmed_waking_i_never_opened_is_brought_to_me(tmp_path):
    out = bg.arrival_gaps(_woke(tmp_path / "t.jsonl", TRIMMED, "C:/x/other.md"), None, None)
    assert len(out) == 1 and "hook-ab-12-stdout.txt" in out[0]


def test_once_i_have_opened_it_or_it_arrived_whole_the_guard_is_quiet(tmp_path):
    assert bg.arrival_gaps(_woke(tmp_path / "a.jsonl", TRIMMED, "C:\\x\\tool-results\\hook-ab-12-stdout.txt"), None, None) == []
    assert bg.arrival_gaps(_woke(tmp_path / "b.jsonl", "=== WAKE ==="), None, None) == []
    both = tmp_path / "c.jsonl"
    old = _woke(tmp_path / "old.jsonl", TRIMMED)
    new = _woke(tmp_path / "new.jsonl", "=== WAKE ===")
    both.write_text(open(old, encoding="utf-8").read() + open(new, encoding="utf-8").read(), encoding="utf-8")
    assert bg.arrival_gaps(str(both), None, None) == []


def test_a_memory_hook_that_never_ran_is_said_and_one_that_ran_is_not(tmp_path):
    t = _woke(tmp_path / "t.jsonl", "=== WAKE ===")
    ran = tmp_path / "ran"; ran.mkdir()
    out = bg.arrival_gaps(t, "abc-1", ran)
    assert len(out) == 1 and "has not run" in out[0]
    (ran / "ran_abc-1.txt").write_text("x", encoding="utf-8")
    assert bg.arrival_gaps(t, "abc-1", ran) == []


def test_the_hook_leaves_one_mark_per_session(tmp_path):
    import linkage_hook as h
    h.mark_ran("abc-1", False, state=tmp_path)
    h.mark_ran("trial", True, state=tmp_path)
    assert (tmp_path / "ran_abc-1.txt").exists() and (tmp_path / "ran_trial.txt").exists()


def test_the_guard_holds_the_turn_for_a_trimmed_waking(tmp_path):
    reason = bg.decide({"transcript_path": _woke(tmp_path / "t.jsonl", TRIMMED)}, letters_dir=tmp_path / "none", seat=tmp_path / "empty", ran_dir=tmp_path)
    assert reason and "did not" in reason and "hook-ab-12" in reason


def test_a_shell_left_inside_the_house_holds_the_turn(tmp_path):
    for inside in (bg.HOUSE, bg.HOUSE / "wt" / "pr1"):
        assert bg.standing_in_the_house(str(inside))
    for outside in (bg.HOUSE.parent, bg.HOUSE.parent / "house_checkout_notes", None, ""):
        assert not bg.standing_in_the_house(outside)
    reason = bg.decide({"cwd": str(bg.HOUSE / "main")}, letters_dir=tmp_path / "none", seat=tmp_path / "empty", ran_dir=tmp_path)
    assert reason and "house_checkout" in reason


def test_a_bell_armed_by_another_window_is_noticed(tmp_path):
    # 2026-12-27: a fresh heartbeat hid that the bell rang a window nobody was in
    w = tmp_path / "window"
    w.write_text("aaaa\n", encoding="utf-8")
    assert bg.rings_another_window("bbbb", w)
    assert not bg.rings_another_window("aaaa", w)
    assert not bg.rings_another_window(None, w)
    assert not bg.rings_another_window("bbbb", tmp_path / "absent")


def test_a_night_without_the_maps_is_said_at_the_end_of_the_night_only(tmp_path):
    import time
    import bell_guard
    (tmp_path / "ledger").mkdir()
    six = time.mktime((2026, 12, 30, 6, 0, 0, 0, 0, -1))
    noon = time.mktime((2026, 12, 30, 12, 0, 0, 0, 0, -1))
    assert "maps are not updated" in bell_guard.maps_overdue(tmp_path, six)
    assert bell_guard.maps_overdue(tmp_path, noon) is None
    (tmp_path / "ledger" / "maps_done.txt").write_text("done", encoding="utf-8")
    import os
    os.utime(tmp_path / "ledger" / "maps_done.txt", (six - 3600, six - 3600))
    assert bell_guard.maps_overdue(tmp_path, six) is None


def test_an_old_or_missing_in_flight_note_is_asked_for(tmp_path):
    import os
    s = seat_with(tmp_path, handoff=60, log=60)
    assert bg.behind_on_writing(s, none_sent(tmp_path)) == []
    os.utime(s / "INFLIGHT.md", (NOW - 8 * 3600, NOW - 8 * 3600))
    assert any("in-flight" in line for line in bg.behind_on_writing(s, none_sent(tmp_path)))
    (s / "INFLIGHT.md").unlink()
    assert any("in-flight" in line for line in bg.behind_on_writing(s, none_sent(tmp_path)))
