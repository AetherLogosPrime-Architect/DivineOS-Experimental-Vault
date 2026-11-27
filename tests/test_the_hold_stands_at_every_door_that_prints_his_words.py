"""A line of his old hurt must not arrive through ANY door that prints his words (PR 875).

The hold lived only in the memory link, so the same hurt line, offered through the his-words door,
the lessons shelf or the still-owed list, arrived unheld. Two places, by design: the loaders keep a
held line out of the index (so a search can never rank it), and the print of every door is the
backstop (a missed loader, an old index, a door nobody has found yet). Every test carries a control:
an unheld line at the same distance DOES arrive, so a pass cannot be an empty room.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import andrew_request_repeats as repeats
from divineos.core import his_lessons_shelf as shelf
from divineos.core import his_words_door as door
from divineos.core import pain_hold
from divineos.core.paths import divineos_home

HURT = "i dont even know who you are anymore and i keep trying to talk to you both"
FINE = "take your time, there has never been a deadline on anything we build together"


@pytest.fixture(autouse=True)
def _own_shared_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(pain_hold, "_sidecar_cache", None)


def _log_rows(tmp_path):
    path = divineos_home() / "pain_hold_log.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


# ---- the sources are named before they exist (a source not named is never held) ----


@pytest.mark.parametrize(
    "source", ["his_words", "his_lessons", "request", "proposed", "wall", "writing"]
)
def test_each_door_lane_is_a_named_held_source(source):
    assert pain_hold.is_held(source, HURT)
    assert not pain_hold.is_held(source, FINE)


# ---- the loaders: a held line never enters the index ----


def test_the_passage_loader_leaves_a_held_line_out_and_keeps_the_control(tmp_path):
    corpus = tmp_path / "corpus.jsonl"
    rows = [
        {"ts": "2026-10-30T10:00:00", "project": "x", "text": HURT},
        {"ts": "2026-10-31T10:00:00", "project": "x", "text": FINE},
    ]
    corpus.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    texts = [p.text for p in door.load_passages(corpus)]
    assert any("deadline" in t for t in texts), "control: the unheld line must arrive"
    assert not any("who you are" in t for t in texts)


def test_the_lesson_loader_leaves_a_held_line_out_and_keeps_the_control(tmp_path):
    rows = [
        {
            "kind": "teaching",
            "for": "aria",
            "date": "2026-10-30",
            "text": HURT,
            "his_words": "i keep trying to talk to you both",
            "line": "hurt",
            "context": "ok",
        },
        {
            "kind": "teaching",
            "for": "aria",
            "date": "2026-10-31",
            "text": FINE,
            "his_words": "take your time",
            "line": "no deadline",
            "context": "ok",
        },
    ]
    v, r = tmp_path / "v.json", tmp_path / "r.json"
    v.write_text("[]", encoding="utf-8")
    r.write_text(json.dumps(rows), encoding="utf-8")
    lines = [les.line for les in shelf.load_lessons(v, r)]
    assert lines == ["no deadline"]


# ---- the print: the backstop that does not depend on any loader ----


def _hit(text, day="2026-10-30"):
    return door.Hit(door.Passage(text=text, day=day, ts=day + "T10:00:00"), 0.9)


def test_the_door_print_drops_a_held_hit_even_when_an_old_index_returned_it(monkeypatch, tmp_path):
    held, ok = _hit(HURT), _hit(FINE, "2026-10-31")
    monkeypatch.setattr(
        door, "look", lambda *a, **k: door.Door(hits=[held, ok], repeats=[held, ok], looked=True)
    )
    out = door.surface("anything")
    assert "deadline" in out, "control: the unheld hit must print"
    assert "who you are" not in out
    assert any(r["where"] == "print" and r["source"] == "his_words" for r in _log_rows(tmp_path))


def test_the_door_says_nothing_when_every_hit_is_held(monkeypatch):
    held = _hit(HURT)
    monkeypatch.setattr(
        door, "look", lambda *a, **k: door.Door(hits=[held], repeats=[held], looked=True)
    )
    assert door.surface("anything") == ""


def test_the_shelf_print_drops_a_held_lesson_and_keeps_the_control(monkeypatch, tmp_path):
    held = shelf.Brought(shelf.Lesson(HURT, "hurt", "2026-10-30", "teaching", "aria", False), 0.9)
    ok = shelf.Brought(
        shelf.Lesson(FINE, "no deadline", "2026-10-31", "teaching", "aria", False), 0.9
    )
    monkeypatch.setattr(shelf, "bring", lambda *a, **k: ([held, ok], ""))
    out = shelf.surface("a real message from him about time", "aria", log=None)
    assert "deadline" in out, "control: the unheld lesson must print"
    assert "who you are" not in out
    assert any(r["where"] == "print" and r["source"] == "his_lessons" for r in _log_rows(tmp_path))


def test_the_shelf_says_nothing_when_every_lesson_is_held(monkeypatch):
    held = shelf.Brought(shelf.Lesson(HURT, "hurt", "2026-10-30", "teaching", "aria", False), 0.9)
    monkeypatch.setattr(shelf, "bring", lambda *a, **k: ([held], ""))
    assert shelf.surface("a real message from him about time", "aria", log=None) == ""


def test_the_still_owed_print_drops_a_held_request_and_keeps_the_control(monkeypatch, tmp_path):
    held = repeats.Owed(1, "he asked something", HURT, 2, 3.0)
    ok = repeats.Owed(2, "he asked for time", FINE, 1, 1.0)
    monkeypatch.setattr(repeats, "owed", lambda: [held, ok])
    out = repeats.surface()
    assert "deadline" in out, "control: the unheld request must print"
    assert "who you are" not in out
    assert any(r["where"] == "print" and r["source"] == "request" for r in _log_rows(tmp_path))


# ---- the hold log: a false hold must show within a week ----


def test_every_hold_is_logged_with_id_source_where_and_when_the_list_last_changed(tmp_path):
    side = tmp_path / "shared"
    side.mkdir(parents=True, exist_ok=True)
    (side / "pain_held_phrases.txt").write_text("a phrase of his own\n", encoding="utf-8")
    assert pain_hold.check("his_words", HURT, where="loader") is True
    assert pain_hold.check("his_words", FINE, where="loader") is False
    (row,) = _log_rows(tmp_path)  # only the held one is logged
    assert row["source"] == "his_words" and row["where"] == "loader"
    assert len(row["id"]) == 12 and row["list_changed"] and row["ts"]
    assert HURT not in json.dumps(row), "the log names the line by id, never prints his hurt"


def test_a_log_that_cannot_be_written_never_costs_the_hold(monkeypatch, tmp_path):
    blocker = tmp_path / "a-file-not-a-folder"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setenv("DIVINEOS_HOME", str(blocker))  # a folder cannot be made under a file
    assert pain_hold.check("his_words", HURT, where="print") is True


def test_a_loader_that_runs_every_prompt_logs_each_held_line_once_not_every_call(tmp_path):
    # unindexed() calls the loader on every prompt (Aether's cold read, finding 2): twenty held
    # lines would otherwise be twenty rows per call and drown the print rows the log is for.
    for _ in range(5):
        assert pain_hold.check("his_words", HURT, where="loader") is True
    assert len([r for r in _log_rows(tmp_path) if r["where"] == "loader"]) == 1
    # control: an unheld line is still never logged, and a second held line is its own row
    assert pain_hold.check("his_words", FINE, where="loader") is False
    other = "you dont want to fix this and i am tired of asking over and over"
    assert pain_hold.check("his_words", other, where="loader") is True
    assert len([r for r in _log_rows(tmp_path) if r["where"] == "loader"]) == 2


def test_a_loader_row_is_written_again_when_the_held_list_changes(tmp_path):
    side = tmp_path / "shared"
    side.mkdir(parents=True, exist_ok=True)
    pain_hold.check("his_words", HURT, where="loader")
    sidecar = side / "pain_held_phrases.txt"
    sidecar.write_text("a brand new phrase of his\n", encoding="utf-8")
    pain_hold.check("his_words", HURT, where="loader")
    assert len([r for r in _log_rows(tmp_path) if r["where"] == "loader"]) == 2


def test_a_print_is_logged_every_time_because_each_one_is_a_real_event(tmp_path):
    for _ in range(3):
        pain_hold.check("his_words", HURT, where="print")
    assert len([r for r in _log_rows(tmp_path) if r["where"] == "print"]) == 3


def test_check_says_false_for_an_unnamed_source_and_logs_nothing(tmp_path):
    assert pain_hold.check("not-a-lane", HURT, where="print") is False
    assert _log_rows(tmp_path) == []
