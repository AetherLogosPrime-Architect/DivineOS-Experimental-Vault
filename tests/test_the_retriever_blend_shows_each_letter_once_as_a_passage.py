"""The retriever blend (the catch-up with main): a letter is shown once, as a passage, and warm builds the passages.

Aether's retriever file is the base. It loads each letter whole (`_load_letters`, the `letter` lane); my seat replaced
that with passages (`letter_passages`, searched by the v2 retriever), which carry source "letter" so the readers that
name that source keep working. Both together would show a letter twice, so the whole-letter loader and its lane are
not in the blend. walk-8a8771de1150.

The tests drive the real functions with the loaders and the index replaced by known values, because the loaders and the
index are tested in their own files.
"""

from __future__ import annotations

import numpy as np

from divineos.core import letter_passages, pain_hold, vector_drawer
from divineos.core import memory_linkage_retriever as v1
from divineos.core import memory_linkage_retriever_v2 as v2

LANE_LOADERS = (
    "_load_corrections",
    "_load_knowledge",
    "_load_wall",
    "_load_memory_files",
    "_load_exploration",
    "_load_worklist",
    "_load_moments",
    "_load_maps",
    "_load_writing",
)


def _empty_lanes(monkeypatch):
    for name in LANE_LOADERS:
        monkeypatch.setattr(v1, name, lambda: [])
    monkeypatch.setattr(v1, "_resolve_deferred", lambda lanes: None)
    v1._EMBEDDING_CACHE.clear()


def test_the_cache_has_no_whole_letter_lane_so_a_letter_cannot_show_twice(monkeypatch):
    _empty_lanes(monkeypatch)
    v1._ensure_cache()
    assert "letter" not in v1._EMBEDDING_CACHE
    assert not hasattr(v1, "_load_letters")


def test_an_empty_or_failed_build_is_reported_in_the_counts_not_hidden(monkeypatch):
    """The boundary at zero (Knuth): nothing built must read as 0 passages in the answer, not raise and not vanish."""
    for name in LANE_LOADERS:
        monkeypatch.setattr(v1, name, lambda: [])
    monkeypatch.setattr(
        vector_drawer, "fill", lambda texts, progress=None: {"computed": 0, "asked": 0}
    )
    monkeypatch.setattr(
        letter_passages,
        "build",
        lambda progress=None: {"letters": 0, "passages": 0, "computed": 0},
    )
    out = v1.warm()
    assert out["letters"] == 0 and out["letter_passages"] == 0


def test_warm_builds_the_letter_passages_beside_the_drawer(monkeypatch):
    for name in LANE_LOADERS:
        monkeypatch.setattr(v1, name, lambda: [])
    monkeypatch.setattr(
        vector_drawer, "fill", lambda texts, progress=None: {"computed": 2, "asked": 3}
    )
    calls: list[str] = []

    def fake_build(progress=None):
        calls.append("built")
        return {"letters": 5, "passages": 40, "computed": 7}

    monkeypatch.setattr(letter_passages, "build", fake_build)
    out = v1.warm()
    assert calls == ["built"]
    assert out["letters"] == 5 and out["letter_passages"] == 40
    assert out["computed"] == 2 + 7 and out["asked"] == 3 + 40


class _Hit:
    letter_id = "a-letter.md"
    title = "A letter"
    text = "a passage that matches what he just said"
    similarity = 0.7
    mtime = 1.0
    path = "/shared/letters/a-letter.md"


def test_a_letter_passage_comes_out_with_source_letter(monkeypatch):
    monkeypatch.setattr(letter_passages, "best_letters", lambda vec, k, floor: ([_Hit()], None))
    monkeypatch.setattr(letter_passages, "staleness", lambda: None)
    monkeypatch.setattr("divineos.core.questions_from_him.turn_shape", lambda prompt: "work")
    ((payload, _key),) = v2._letter_candidates(np.ones(4, dtype=np.float32), "fix the table page")
    assert payload.source == "letter"
    assert payload.content_kind == "snippet"


def test_a_letter_passage_is_held_back_when_his_message_is_about_how_he_feels(monkeypatch):
    monkeypatch.setattr(letter_passages, "best_letters", lambda vec, k, floor: ([_Hit()], None))
    monkeypatch.setattr(letter_passages, "staleness", lambda: None)
    monkeypatch.setattr("divineos.core.questions_from_him.turn_shape", lambda prompt: "feeling")
    assert v2._letter_candidates(np.ones(4, dtype=np.float32), "i feel low today") == []


def test_a_letter_passage_is_under_the_grief_guard():
    assert "letter" in pain_hold.HELD_SOURCES
