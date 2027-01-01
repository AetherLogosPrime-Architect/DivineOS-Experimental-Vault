"""His earlier asks come back by meaning, each of his lines once, and far things stay out."""
import numpy as np

import his_asks as A

ROWS = [("Jul", "BUILD", "build memory linking", "link it"), ("Aug", "BUILD", "memory again", "link it"),
        ("Sep", "ONCE", "clean the disk", "my drive is full")]


def encode(texts):
    return np.array([[1.0, 0.0] if ("memory" in t or "remember" in t) else [0.0, 1.0] for t in texts])


def test_the_near_ones_come_and_the_same_line_of_his_only_once():
    hits = A.nearest("remember what he said", ROWS, encode)
    assert [r[3] for _, r in hits] == ["link it"]


def test_nothing_near_is_nothing():
    assert A.nearest("remember", [ROWS[2]], encode) == []
    assert A.nearest("remember", [], encode) == []


def test_not_being_able_to_look_is_said(monkeypatch, tmp_path):
    monkeypatch.setattr(A, "ASKS", tmp_path / "missing.tsv")
    assert A.lines_for("x")[0].startswith("COULD NOT LOOK")


def test_his_own_line_comes_only_when_asked_for():
    row = ("Jul", "BUILD", "build memory linking", "WHY IS THIS NOT DONE")
    assert A.shown(row) == "Jul BUILD: build memory linking"
    assert "WHY IS THIS NOT DONE" in A.shown(row, his_words=True)
