import json

import numpy as np

import linkage_hook
import pins
import wake

PINS = {"a": {"says": "do the whole job", "when": ["keep going"], "always": True},
        "b": {"says": "only touched tests", "when": ["run tests"]}}


def encode(texts):
    table = {"keep going": [1, 0], "run tests": [0, 1], "go on then": [0.9, 0.436], "taco night": [-1, 0]}
    return np.array([table[t] for t in texts], dtype=float)


def test_a_pin_comes_when_its_moment_does_closest_first():
    assert [n for n, _ in pins.matching("go on then", encode, PINS)] == ["a", "b"]
    assert pins.matching("taco night", encode, PINS) == []


def test_pins_are_said_every_time_even_with_no_note_found(tmp_path):
    (tmp_path / "token").write_text("s", encoding="utf-8")
    found = {"pins": [["a", "do the whole job"]]}
    data = {"prompt": "there is so much else to do", "session_id": "x"}
    for _ in range(2):
        out = linkage_hook.run(data, ask_fn=lambda m, s: found, state=tmp_path)
        assert out == "Nailed in place (a): do the whole job"


def test_the_always_pins_arrive_after_a_squeeze(tmp_path):
    (tmp_path / "PINS.json").write_text(json.dumps(PINS), encoding="utf-8")
    for d in ("ledger", "tools"):
        (tmp_path / d).mkdir()
    out = wake.compose(tmp_path, "bell")
    assert "do the whole job" in out and "only touched tests" not in out
