import json

import linkage_hook as h
import linkage_mark as m

HIT = {"note": "n.md", "day": "2026-12-20", "sentence": "Just decide and say what you chose."}


def test_wrong_mutes_that_sentence_everywhere_and_sinks_its_note(tmp_path, monkeypatch):
    marks = tmp_path / "marks.json"
    monkeypatch.setattr(m, "MARKS", marks)
    monkeypatch.setattr(m.load, "__defaults__", (marks,))
    state = tmp_path / "st"
    assert h.already_shown("a", HIT, state) is False
    assert m.main(["x", "wrong"], last=state / "last_shown.json", path=marks) == 0
    assert h.already_shown("another-session", HIT, state) is True
    assert m.load(marks)["weight"]["n.md"] == -0.02


def test_weights_are_bounded_and_right_raises(tmp_path):
    marks = tmp_path / "marks.json"
    for _ in range(9):
        w = m.mark("right", "k", "n.md", marks)
    assert w == 0.08
    assert m.mark("wrong", "k", "n.md", marks) == 0.06 and json.loads(marks.read_text())["muted"] == ["k"]


def test_marking_with_nothing_shown_says_so(tmp_path):
    assert m.main(["x", "wrong"], last=tmp_path / "none.json", path=tmp_path / "m.json") == 3
    assert m.main(["x", "maybe"]) == 2
