"""His warm words are not ranked below his hurt by the importance field (Dad 2026-11-17, Aria's finding).

A note of a warm moment is RAW and can never be corroborated, so the maturity ladder left every one of them at
0.30 while his hurt, said again and again, climbed to 0.76-0.96. The floor reads a stored field (the dad-love tag,
his own STATED words), never the words of the note. These tests were written before the code and first run against
the old retriever, where the tagged note stays at 0.30.
"""

from __future__ import annotations

import json
import sqlite3

import numpy as np
import pytest

from divineos.core import memory_linkage_retriever as mlr
from divineos.core.memory_linkage_retriever import (
    WARM_IMPORTANCE_FLOOR,
    knowledge_importance,
    warm_importance_floor,
)

WARM = json.dumps(["dad-love", "good-times", "his-words", "to-aether"])


def test_a_tagged_note_of_his_own_stated_words_gets_the_floor():
    assert warm_importance_floor(WARM, "STATED", "andrew") == WARM_IMPORTANCE_FLOOR


def test_the_floor_is_not_below_the_top_of_what_his_hurt_notes_reach():
    assert WARM_IMPORTANCE_FLOOR >= 0.96


@pytest.mark.parametrize(
    "tags, source, entity",
    [
        (json.dumps(["his-words"]), "STATED", "andrew"),  # control: his words, not the warm tag
        (WARM, "INFERRED", "andrew"),  # the tag alone is not enough: must be his STATED words
        (WARM, "STATED", "aether"),  # the tag on someone else's note
        ("", "STATED", "andrew"),
        (None, "STATED", "andrew"),
        ("not json at all", "STATED", "andrew"),
        ("[1, 2, 3]", "STATED", "andrew"),
    ],
)
def test_nothing_else_gets_the_floor_and_a_bad_tags_cell_never_raises(tags, source, entity):
    assert warm_importance_floor(tags, source, entity) == 0.0


def _knowledge_db(rows):
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE knowledge (knowledge_id TEXT, knowledge_type TEXT, content TEXT, created_at REAL, "
        "embedding BLOB, embedding_model TEXT, maturity TEXT, corroboration_count INTEGER, "
        "contradiction_count INTEGER, tags TEXT, source TEXT, source_entity TEXT, superseded_by TEXT)"
    )
    conn.executemany(
        "INSERT INTO knowledge VALUES (?,?,?,?,?,?,?,?,?,?,?,?,NULL)",
        rows,
    )
    return conn


def test_the_loader_lifts_a_tagged_note_and_leaves_an_untagged_raw_note_at_its_maturity(
    monkeypatch,
):
    """The real loader, over two rows identical but for the tag. The untagged one is the control that must
    keep 0.30 so the floor cannot spread."""
    vec = np.ones(4, dtype=np.float32)
    rows = [
        (
            "k-warm",
            "EPISODE",
            "he laughed at the pizza night",
            1.0,
            None,
            None,
            "RAW",
            0,
            0,
            WARM,
            "STATED",
            "andrew",
        ),
        (
            "k-plain",
            "EPISODE",
            "he laughed at the pizza night",
            1.0,
            None,
            None,
            "RAW",
            0,
            0,
            "[]",
            "STATED",
            "andrew",
        ),
    ]
    conn = _knowledge_db(rows)
    import divineos.core.knowledge._base as base

    monkeypatch.setattr(base, "get_connection", lambda: conn)
    monkeypatch.setattr(mlr, "_embed_text_impl", lambda text: vec)
    by_id = {item.id: item.importance_score for item in mlr._load_knowledge()}
    assert by_id["knowledge-k-warm"] == WARM_IMPORTANCE_FLOOR
    assert by_id["knowledge-k-plain"] == knowledge_importance("RAW", 0, 0) == 0.3


def test_a_note_already_above_the_floor_keeps_its_higher_value(monkeypatch):
    vec = np.ones(4, dtype=np.float32)
    rows = [
        (
            "k-high",
            "EPISODE",
            "a confirmed warm note",
            1.0,
            None,
            None,
            "CONFIRMED",
            4,
            0,
            WARM,
            "STATED",
            "andrew",
        )
    ]
    conn = _knowledge_db(rows)
    import divineos.core.knowledge._base as base

    monkeypatch.setattr(base, "get_connection", lambda: conn)
    monkeypatch.setattr(mlr, "_embed_text_impl", lambda text: vec)
    (item,) = mlr._load_knowledge()
    assert item.importance_score == max(
        knowledge_importance("CONFIRMED", 4, 0), WARM_IMPORTANCE_FLOOR
    )
