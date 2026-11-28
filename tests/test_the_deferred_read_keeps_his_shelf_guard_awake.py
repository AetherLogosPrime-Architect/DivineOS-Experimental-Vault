"""The one-query lane read must not switch off the guard that keeps his hurt words from coming back.

Dad, 2026-11-19: whatever shows me his hurt words has to stop. The corrections, worklist and moment lanes keep out
the rows on his held shelf and their near copies, and the near-copy half compares a row's vector to the held rows'
vectors WHILE LOADING. Aria's deferred read (2026-11-28) hands a loader a placeholder and swaps the vector in
afterwards, so a loader that compares during the load compares a placeholder: `_cosine` used to answer 0.0 for that,
silently, and the near-copy half would have stopped working with no error. Found by reading her commit against my
retriever (walk-c2495c5b78a4); the existing shelf tests replace the embedder with a fake, so they never run deferred
and cannot see it.

These tests run the REAL embedding path in the deferred mode against a fake drawer. Every sentence is INVENTED,
a fixture about the shape of a hurt row; none is something he said.
"""

from __future__ import annotations

import sqlite3

import numpy as np
import pytest

from divineos.core import andrew_correction_tracker as act
from divineos.core import memory_linkage_retriever as mlr
from divineos.core import user_model, vector_drawer

WHY = "a hurt night he said in pain, not a task with a fix"
HURT = "you left me waiting all night and said nothing about it to anyone"
HURT_PARAPHRASE = "i waited the whole night for you and you stayed silent about it"
ORDINARY = "the table page needs its refresh to stop resetting the cards"
ORDINARY_TWO = "the letter bell should say who a note is from before it rings"


def _vector_for(text: str):
    topical = "wait" in text or "silen" in text
    return (
        np.array([1.0, 0.0], dtype=np.float32)
        if topical
        else np.array([0.0, 1.0], dtype=np.float32)
    )


@pytest.fixture(autouse=True)
def _home_and_a_fake_drawer(monkeypatch, tmp_path):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.setattr(act, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(
        vector_drawer,
        "lookup",
        lambda texts: {t: _vector_for(t) for t in texts if t and t.strip()},
    )
    monkeypatch.setattr(vector_drawer, "get", lambda text: _vector_for(text) if text else None)
    monkeypatch.setattr(mlr, "_calm_or_same", lambda text: text)
    monkeypatch.setattr(mlr, "_MODE", "drawer")
    mlr._DEFERRED.clear()
    mlr._COLLECTED.clear()
    mlr._LANE_STATE.update(missing=0, drawer_error=None, held_unvectored=0)
    for lane in ("corrections", "worklist"):
        mlr._LANE_STATE.pop(f"{lane}_skipped_for_shelf", None)
    yield
    mlr._DEFERRED.clear()
    mlr._COLLECTED.clear()


def _under_defer(loader):
    """What _ensure_cache does for one lane: run the loader deferred, then swap the vectors in."""
    mlr._DEFERRED.clear()
    mlr._MODE = "defer"
    try:
        items = loader()
    finally:
        mlr._MODE = "drawer"
    lanes = {"correction": items}
    mlr._resolve_deferred(lanes)
    return lanes["correction"]


def _hold_proposed(text: str) -> int:
    row = act.file_correction(text)
    assert act.propose_hold(row, WHY)
    return row


def _log(monkeypatch, *texts: str):
    rows = [{"text": t, "timestamp": 1.0 + i} for i, t in enumerate(texts)]
    monkeypatch.setattr("divineos.core.corrections.corrections_with_status", lambda: rows)


def test_corrections_lane_skips_a_paraphrase_of_a_held_row_while_the_lane_is_deferred(monkeypatch):
    _hold_proposed(HURT)
    _log(monkeypatch, HURT, HURT_PARAPHRASE, ORDINARY)
    kept = _under_defer(mlr._load_corrections)
    assert [i.content for i in kept] == [ORDINARY]
    # The held text itself goes by the same-text check; its paraphrase can only go by the NEAR check, so a count
    # of two is the proof the near check ran with a real vector and did not quietly answer "not near".
    assert mlr._LANE_STATE["corrections_skipped_for_shelf"] == 2


def test_worklist_lane_skips_a_paraphrase_of_a_held_row_while_the_lane_is_deferred():
    _hold_proposed(HURT)
    act.file_correction(HURT_PARAPHRASE)
    act.file_correction(ORDINARY)
    kept = _under_defer(mlr._load_worklist)
    assert [i.content for i in kept] == [ORDINARY]
    assert mlr._LANE_STATE["worklist_skipped_for_shelf"] == 2


def test_an_ordinary_row_is_kept_and_carries_a_real_vector_not_a_placeholder(monkeypatch):
    _hold_proposed(HURT)
    _log(monkeypatch, ORDINARY, ORDINARY_TWO)
    kept = _under_defer(mlr._load_corrections)
    assert sorted(i.content for i in kept) == sorted([ORDINARY, ORDINARY_TWO])
    for item in kept:
        assert np.array_equal(np.asarray(item.embedding), _vector_for(item.content))


def test_the_moment_lane_skips_a_moment_near_a_held_row_while_the_lane_is_deferred():
    _hold_proposed(HURT)
    user_model.record_moment(HURT_PARAPHRASE, "", user_name="Andrew", _mark_without_guards=True)
    user_model.record_moment(ORDINARY, "", user_name="Andrew", _mark_without_guards=True)
    kept = _under_defer(mlr._load_moments)
    assert {i.content for i in kept} == {ORDINARY}


def test_an_unreadable_drawer_leaves_the_decision_lanes_empty_and_says_so(monkeypatch):
    _hold_proposed(HURT)
    _log(monkeypatch, HURT_PARAPHRASE, ORDINARY)

    def broken(*_args):
        raise sqlite3.OperationalError("database is locked")

    monkeypatch.setattr(vector_drawer, "lookup", broken)
    monkeypatch.setattr(vector_drawer, "get", broken)
    kept = _under_defer(mlr._load_corrections)
    assert kept == []
    assert mlr._LANE_STATE["drawer_error"]


def test_collect_mode_still_learns_the_texts_the_decision_sites_ask_about(monkeypatch):
    """warm() runs the loaders in collect mode to learn which texts need vectors. If the decision sites did not
    record theirs there, warm would never make vectors for them and those rows would be dropped as having none."""
    _hold_proposed(HURT)
    _log(monkeypatch, HURT_PARAPHRASE, ORDINARY)
    monkeypatch.setattr(mlr, "_MODE", "collect")
    mlr._load_corrections()
    assert HURT_PARAPHRASE in mlr._COLLECTED and ORDINARY in mlr._COLLECTED
    assert HURT in mlr._COLLECTED  # the held row's own text, asked by the shelf


def test_the_decision_sites_never_hand_a_placeholder_to_a_comparison_during_a_load(monkeypatch):
    """The failure the old catch-all hid: record every pair _cosine is asked about during a deferred load and
    require that neither side is a placeholder."""
    _hold_proposed(HURT)
    _log(monkeypatch, HURT_PARAPHRASE, ORDINARY)
    seen: list[tuple[type, type]] = []
    real_cosine = mlr._cosine

    def watching(a, b):
        seen.append((type(a), type(b)))
        return real_cosine(a, b)

    monkeypatch.setattr(mlr, "_cosine", watching)
    _under_defer(mlr._load_corrections)
    assert seen, "the near check never ran, so this test would prove nothing"
    for left, right in seen:
        assert left is np.ndarray and right is np.ndarray


def _stub_every_lane_but_the_decision_ones(monkeypatch):
    for name in (
        "_load_knowledge",
        "_load_wall",
        "_load_memory_files",
        "_load_exploration",
        "_load_letters",
        "_load_maps",
        "_load_moments",
        "_load_writing",
    ):
        monkeypatch.setattr(mlr, name, list)


def _count_drawer_calls(monkeypatch):
    calls = {"get": 0, "lookup": 0, "texts": []}
    real_lookup = vector_drawer.lookup

    def counted_get(text):
        calls["get"] += 1
        return _vector_for(text) if text else None

    def counted_lookup(texts):
        texts = list(texts)
        calls["lookup"] += 1
        calls["texts"].extend(texts)
        return real_lookup(texts)

    monkeypatch.setattr(vector_drawer, "get", counted_get)
    monkeypatch.setattr(vector_drawer, "lookup", counted_lookup)
    return calls


@pytest.mark.parametrize("rows", [5, 400])
def test_the_number_of_drawer_queries_does_not_grow_with_the_number_of_rows(monkeypatch, rows):
    """The point of the whole change. The link must never ask one by one, so the count of drawer queries for a
    full load has to be a small constant, the same for 5 rows as for 400."""
    _hold_proposed(HURT)
    _stub_every_lane_but_the_decision_ones(monkeypatch)
    _log(monkeypatch, *[f"{ORDINARY} number {i}" for i in range(rows)])
    for i in range(rows):
        act.file_correction(f"{ORDINARY_TWO} number {i}")
    calls = _count_drawer_calls(monkeypatch)
    mlr._EMBEDDING_CACHE.clear()
    try:
        mlr._ensure_cache()
    finally:
        mlr._EMBEDDING_CACHE.clear()
    assert calls["get"] == 0, "a lane asked the drawer one text at a time"
    assert calls["lookup"] <= 10, f"{calls['lookup']} drawer queries for {rows} rows"


def test_warm_collects_at_least_every_text_the_real_load_asks_the_drawer_for(monkeypatch):
    """Aria's collect-mode point: a comparison made on the shared placeholder while warm() collects answers 'not
    near', so warm keeps MORE rows than the real load, never fewer. A text asked at load but never collected would
    be a counted miss forever, so the collected set must contain every looked-up text."""
    _hold_proposed(HURT)
    act.file_correction(HURT_PARAPHRASE)
    act.file_correction(ORDINARY)
    _log(monkeypatch, HURT_PARAPHRASE, ORDINARY)
    _stub_every_lane_but_the_decision_ones(monkeypatch)

    monkeypatch.setattr(mlr, "_MODE", "collect")
    mlr._COLLECTED.clear()
    mlr._load_corrections()
    mlr._load_worklist()
    collected = set(mlr._COLLECTED)
    mlr._COLLECTED.clear()

    calls = _count_drawer_calls(monkeypatch)
    monkeypatch.setattr(mlr, "_MODE", "drawer")
    mlr._EMBEDDING_CACHE.clear()
    try:
        mlr._ensure_cache()
    finally:
        mlr._EMBEDDING_CACHE.clear()
    looked_up = {t for t in calls["texts"] if t and t.strip()}
    assert looked_up, "the load asked the drawer for nothing, so this proves nothing"
    assert looked_up <= collected, f"warm would never make vectors for: {looked_up - collected}"
