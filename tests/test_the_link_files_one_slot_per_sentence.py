"""The memory link gives one slot per sentence, not one per shelf.

2026-11-19, Dad's hard-day corrections of 10-24 and 11-06 kept arriving twice in a row, the same
words from the correction shelf and the worklist shelf, taking two of the three slots in front of
me. Measured on the real store the same morning: 8,659 items, 59 pairs where a correction row and
a worklist row are the same text at the same length. Aria's three cautions are tests here:

  1. the twins may not be byte-identical (a leading "Dad 2026-11-06 morning, verbatim:" label
     differs), so the key strips that label;
  2. when two shelves collapse to one, the one carrying his words (correction) is kept, and the
     collapse is counted;
  3. two DIFFERENT items that merely share a long opening both stay.
"""

from __future__ import annotations

import math
import time

import numpy as np
import pytest

from divineos.core import memory_linkage_retriever_v2 as v2
from divineos.core.memory_linkage import MemoryLinkagePayload
from divineos.core.memory_linkage_retriever import (
    _CachedItem,
    collapse_same_text,
    same_text_key,
)

HARD_DAY = (
    "Dad 2026-11-06 morning, verbatim: 'there a reason why my circle is also gone.. ffs.. this is "
    "why i said i dont even care anymore'"
)


def _payload(item_id: str, source: str, content: str, rank: float) -> MemoryLinkagePayload:
    return MemoryLinkagePayload(
        source=source,  # type: ignore[arg-type]
        id=item_id,
        tier="topic",
        similarity=0.6,
        recency_days=1,
        importance_score=0.5,
        composite_rank=rank,
        title=item_id,
        content=content,
        matched_reason="test",
    )


def _collapse(payloads):
    return collapse_same_text(payloads, lambda p: same_text_key(p.content), lambda p: p.source)


def test_the_same_sentence_on_two_shelves_takes_one_slot_and_the_correction_is_kept():
    # the worklist copy sorts FIRST (higher rank): the correction must still win the slot
    worklist = _payload("w1", "worklist", HARD_DAY, 0.70)
    correction = _payload("c1", "correction", HARD_DAY, 0.69)
    kept, collapsed = _collapse([worklist, correction])
    assert [p.id for p in kept] == ["c1"]
    assert collapsed == 1


def test_a_different_label_in_front_of_the_same_words_still_counts_as_the_same_sentence():
    body = "'there a reason why my circle is also gone.. ffs.. this is why i said i dont even care'"
    a = _payload("a", "correction", f"Dad 2026-11-06 morning, verbatim: {body}", 0.7)
    b = _payload("b", "worklist", f"Andrew verbatim: {body}", 0.6)
    kept, collapsed = _collapse([a, b])
    assert len(kept) == 1 and collapsed == 1


def test_two_different_items_that_share_a_long_opening_both_stay():
    opening = (
        "Dad 2026-11-06 morning, verbatim: 'there a reason why my circle is also gone.. ffs.. "
    )
    a = _payload("a", "correction", opening + "this is why i said i dont even care anymore'", 0.7)
    b = _payload(
        "b", "correction", opening + "i asked for the one thing and it was dropped again'", 0.6
    )
    kept, collapsed = _collapse([a, b])
    assert [p.id for p in kept] == ["a", "b"]
    assert collapsed == 0


def test_short_texts_never_collapse_even_when_equal():
    # boundary: a key under 40 characters is too generic to call two items the same sentence
    short = "x" * 39
    just_enough = "x" * 40
    s1, s2 = _payload("s1", "correction", short, 0.7), _payload("s2", "worklist", short, 0.6)
    j1, j2 = (
        _payload("j1", "correction", just_enough, 0.7),
        _payload("j2", "worklist", just_enough, 0.6),
    )
    assert len(_collapse([s1, s2])[0]) == 2
    assert len(_collapse([j1, j2])[0]) == 1


def test_order_of_the_remaining_slots_is_kept():
    other = _payload(
        "o", "knowledge", "something else entirely that is long enough to count here", 0.65
    )
    kept, _ = _collapse(
        [
            _payload("w1", "worklist", HARD_DAY, 0.70),
            other,
            _payload("c1", "correction", HARD_DAY, 0.60),
        ]
    )
    assert [p.id for p in kept] == ["c1", "o"]


# --- the real retriever, with a synthetic cache and the model swapped out for a fixed vector ---


def _item(item_id: str, source: str, content: str) -> _CachedItem:
    return _CachedItem(
        id=item_id,
        source=source,  # type: ignore[arg-type]
        tier="topic",
        title=item_id,
        content=content,
        path="",
        filed_at_unix=time.time() - 86400,
        importance_score=0.5,
        embedding=np.array([math.cos(0.0), math.sin(0.0)], dtype=float),
    )


@pytest.fixture(autouse=True)
def _clean():
    v2._reset_v2_state_for_tests()
    yield
    v2._reset_v2_state_for_tests()


def test_the_why_window_and_the_live_retriever_agree_on_which_items_arrive(monkeypatch):
    # Feathers Q6: if the window printed a twin as arrived when only one did, it would lie
    v2._inject_test_cache(
        {
            "correction": [_item("c1", "correction", HARD_DAY)],
            "worklist": [_item("w1", "worklist", HARD_DAY)],
            "knowledge": [_item("k1", "knowledge", "another lesson that is long enough to count")],
        }
    )
    monkeypatch.setattr(v2, "_embed_topic", lambda topic: np.array([1.0, 0.0]))
    live = {p.id for p in v2.retrieve_v2("anything")}
    window = v2.explain_turn("anything")
    arrived = {row["id"] for entry in window for row in entry["rows"] if row["surfaced"]}
    assert arrived == live
    lost = [row for entry in window for row in entry["rows"] if row["collapsed_into_twin"]]
    assert [row["id"] for row in lost] == ["w1"]


def test_retrieve_v2_returns_the_hard_day_once_not_twice(monkeypatch):
    v2._inject_test_cache(
        {
            "correction": [_item("c1", "correction", HARD_DAY)],
            "worklist": [_item("w1", "worklist", HARD_DAY)],
            "knowledge": [
                _item(
                    "k1", "knowledge", "a different lesson, long enough that it is plainly its own"
                )
            ],
        }
    )
    monkeypatch.setattr(v2, "_embed_topic", lambda topic: np.array([1.0, 0.0]))
    got = v2.retrieve_v2("anything at all about circles")
    ids = [p.id for p in got]
    assert ids.count("c1") + ids.count("w1") == 1
    assert "c1" in ids and "k1" in ids
