"""Tests for bell_guard.py's letter check: a letter to me that no tool call of mine has named is held, bell or no bell."""
import json
import pathlib
import time

import bell_guard as bg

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
