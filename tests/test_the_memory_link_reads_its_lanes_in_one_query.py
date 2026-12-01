"""The memory link reads its lanes from the drawer in one query, not one per item (walk-cbcf98a2bd25, 2026-11-28).

Measured on this seat, one quiet process: `_ensure_cache` took 0.74 s and 0.56 s of it (76 percent) was inside
`vector_drawer.get`, 3,033 separate lookups; one batched `vector_drawer.lookup` of the same texts takes 0.02 s.
A fresh hook process pays that every message, and under a crowd of other hooks it is what crosses the 15 s cap.

These tests pin what must NOT change while the reading changes: the same vector for every text the per-item path
found, a miss counted and the item dropped exactly as before (never computed in the hook), a drawer that cannot be
read said out loud and never read as an empty lane, and a drawer filled after an earlier load seen by the next one.
The new fact they pin is the call count: the drawer is asked once for the lanes.
"""

from __future__ import annotations

import copy

import numpy as np
import pytest

from divineos.core import memory_linkage_retriever as v1
from divineos.core import memory_linkage_retriever_v2 as v2
from divineos.core import vector_drawer

REAL_GET = vector_drawer.get
REAL_LOOKUP = vector_drawer.lookup


@pytest.fixture(autouse=True)
def temp_drawer(monkeypatch, tmp_path):
    path = tmp_path / "vectors.db"
    monkeypatch.setenv("DIVINEOS_VECTOR_DRAWER", str(path))
    monkeypatch.setattr(vector_drawer, "_READER", None)
    v2._reset_v2_state_for_tests()
    v1._EMBEDDING_CACHE.clear()
    v1._LANE_STATE.update(missing=0, drawer_error=None)
    yield path
    v1._EMBEDDING_CACHE.clear()
    v2._reset_v2_state_for_tests()


def _fake_encode_many(batch):
    out = []
    for text in batch:
        rng = np.random.default_rng(abs(hash(text)) % (2**32))
        vec = rng.standard_normal(384).astype(np.float32)
        out.append(vec / np.linalg.norm(vec))
    return np.vstack(out)


def _item(text, embedding):
    return v1._CachedItem(
        id=f"t-{abs(hash(text))}",
        source="correction",
        tier="constraint",
        title=text[:60],
        content=text,
        path="",
        filed_at_unix=0.0,
        importance_score=0.5,
        embedding=embedding,
    )


def _install_lane(monkeypatch, texts):
    """One real-shaped loader (ask the drawer per text, skip a miss, build the item) and every other lane empty.

    The maps and moments lanes came after these tests were written; left unstubbed, the maps lane read this
    seat's real map data (987 items) into a test that counts missing vectors."""

    def loader():
        items = []
        for text in texts:
            embedding = v1._embed_text_impl(text)
            if embedding is None:
                continue
            items.append(_item(text, embedding))
        return items

    monkeypatch.setattr(v1, "_load_corrections", loader)
    for name in (
        "_load_knowledge",
        "_load_wall",
        "_load_memory_files",
        "_load_exploration",
        "_load_worklist",
        "_load_writing",
        "_load_maps",
        "_load_moments",
    ):
        monkeypatch.setattr(v1, name, list)


def _count_drawer_calls(monkeypatch):
    calls = {"get": 0, "lookup": 0}

    def counted_get(text):
        calls["get"] += 1
        return REAL_GET(text)

    def counted_lookup(texts):
        calls["lookup"] += 1
        return REAL_LOOKUP(texts)

    monkeypatch.setattr(vector_drawer, "get", counted_get)
    monkeypatch.setattr(vector_drawer, "lookup", counted_lookup)
    return calls


FILED = [f"a filed memory number {i}" for i in range(40)]
UNFILED = [f"a memory nobody has filed a vector for {i}" for i in range(5)]


def test_the_drawer_is_asked_once_for_the_lanes_not_once_per_item(monkeypatch):
    vector_drawer.fill(FILED, encode_many=_fake_encode_many)
    _install_lane(monkeypatch, FILED + UNFILED)
    calls = _count_drawer_calls(monkeypatch)
    v1._ensure_cache()
    assert calls["get"] == 0, "the lanes still ask the drawer one text at a time"
    assert calls["lookup"] == 1, "the lanes should ask the drawer once, all texts together"


def test_every_item_gets_the_same_vector_the_per_item_path_gave_it(monkeypatch):
    vector_drawer.fill(FILED, encode_many=_fake_encode_many)
    _install_lane(monkeypatch, FILED + UNFILED)
    v1._ensure_cache()
    items = v1._EMBEDDING_CACHE["correction"]
    assert [i.content for i in items] == FILED, "the filed items, in order, and only those"
    for item in items:
        assert np.array_equal(item.embedding, REAL_GET(item.content))


def test_a_text_with_no_stored_vector_is_dropped_and_counted_never_computed(monkeypatch):
    vector_drawer.fill(FILED, encode_many=_fake_encode_many)
    _install_lane(monkeypatch, FILED + UNFILED)
    monkeypatch.setattr(
        vector_drawer,
        "_bulk_encoder",
        lambda: pytest.fail("the reply-start path computed a vector"),
    )
    v1._ensure_cache()
    assert v1.lane_state()["missing"] == len(UNFILED)
    assert v1.lane_state()["drawer_error"] is None


def test_an_unreadable_drawer_says_so_and_never_reads_as_an_empty_lane(monkeypatch, tmp_path):
    folder = tmp_path / "a_folder_where_the_drawer_should_be"
    folder.mkdir()
    monkeypatch.setenv("DIVINEOS_VECTOR_DRAWER", str(folder))
    _install_lane(monkeypatch, FILED)
    v1._ensure_cache()
    assert v1.lane_state()["drawer_error"], "an unreadable drawer was not reported"
    assert v1._EMBEDDING_CACHE["correction"] == []


def test_a_drawer_filled_after_an_earlier_load_is_seen_by_the_next_load(monkeypatch):
    # The hazard the walk named (Knuth): a vector table remembered across loads would be stale after warm() fills
    # the drawer in the same process.
    _install_lane(monkeypatch, FILED)
    v1._ensure_cache()
    assert v1._EMBEDDING_CACHE["correction"] == []
    vector_drawer.fill(FILED, encode_many=_fake_encode_many)
    v1._EMBEDDING_CACHE.clear()
    v1._ensure_cache()
    assert len(v1._EMBEDDING_CACHE["correction"]) == len(FILED)


def test_an_empty_drawer_counts_every_item_as_missing(monkeypatch):
    # Zero (Knuth): nothing filed means every item is a counted miss, not a silent empty answer.
    _install_lane(monkeypatch, FILED)
    v1._ensure_cache()
    assert v1.lane_state()["missing"] == len(FILED)


def test_a_loader_that_copies_its_vector_is_refused_out_loud_never_kept_as_a_zero(monkeypatch):
    # The worst case the walk found (Taleb): the swap works by object identity, so a copied placeholder could no
    # longer be matched to its text and would score zero against everything, with no error.
    vector_drawer.fill(FILED, encode_many=_fake_encode_many)

    def copying_loader():
        return [_item(t, copy.copy(v1._embed_text_impl(t))) for t in FILED[:3]]

    monkeypatch.setattr(v1, "_load_corrections", copying_loader)
    for name in (
        "_load_knowledge",
        "_load_wall",
        "_load_memory_files",
        "_load_exploration",
        "_load_worklist",
        "_load_writing",
        "_load_maps",
        "_load_moments",
    ):
        monkeypatch.setattr(v1, name, list)
    v1._ensure_cache()
    assert v1._EMBEDDING_CACHE["correction"] == []
    assert "changed a deferred vector" in v1.lane_state()["drawer_error"]


def _only_the_other_loaders_empty(monkeypatch, corrections_loader):
    monkeypatch.setattr(v1, "_load_corrections", corrections_loader)
    for name in (
        "_load_knowledge",
        "_load_wall",
        "_load_memory_files",
        "_load_exploration",
        "_load_worklist",
        "_load_writing",
        "_load_maps",
        "_load_moments",
    ):
        monkeypatch.setattr(v1, name, list)


def test_a_loader_that_compares_its_deferred_vector_fails_loudly_never_quietly_as_zero(monkeypatch):
    # The third shape in the family (Aether's cold read, 2026-11-28): on his seat a loader does arithmetic on an
    # item's vector while it loads (a held-shelf near-copy check keeps a paraphrase of a held row out). Under
    # defer the vector is a placeholder, and a one-number zeros array scored 0.0 against everything, so the check
    # would answer "not near" every time with no error. It must raise instead.
    vector_drawer.fill(FILED, encode_many=_fake_encode_many)
    held = _fake_encode_many(["a held row"])[0]

    def comparing_loader():
        items = []
        for text in FILED[:3]:
            embedding = v1._embed_text_impl(text)
            if v1._cosine(embedding, held) >= 0.9:  # a decision made from a vector, during the load
                continue
            items.append(_item(text, embedding))
        return items

    _only_the_other_loaders_empty(monkeypatch, comparing_loader)
    with pytest.raises((TypeError, ValueError)):
        v1._ensure_cache()
    assert v1._EMBEDDING_CACHE == {}
    assert v1._MODE == "drawer"


@pytest.mark.parametrize(
    "use",
    [
        lambda v: v * 2,
        lambda v: v + 1,
        lambda v: v @ v,
        lambda v: np.dot(v, v),
        lambda v: np.linalg.norm(v),
        lambda v: np.asarray(v),
        lambda v: float(v),
        lambda v: v[0],
        lambda v: list(v),
        lambda v: bool(v),
        lambda v: not v,
        lambda v: v.sum(),
    ],
    ids=[
        "multiply",
        "add",
        "matmul",
        "dot",
        "norm",
        "asarray",
        "float",
        "index",
        "iterate",
        "bool",
        "not",
        "sum",
    ],
)
def test_every_way_of_reading_a_deferred_vector_raises_never_returns_a_zero(monkeypatch, use):
    # Knuth and Holmes in the walk: an ndarray subclass let indexing, float(), np.asarray() and truthiness through
    # (and a size-one zeros array is falsy, so 'if not embedding' would have read a placeholder as missing).
    # The placeholder is not an array at all.
    seen = []

    def loader():
        embedding = v1._embed_text_impl(FILED[0])
        seen.append(embedding)
        use(embedding)
        return []

    _only_the_other_loaders_empty(monkeypatch, loader)
    with pytest.raises((TypeError, ValueError, AttributeError)):
        v1._ensure_cache()
    assert seen, "the loader never ran"


def test_a_deferred_vector_can_still_be_held_compared_by_identity_and_used_as_a_key(monkeypatch):
    held_for_later = {}

    def loader():
        embedding = v1._embed_text_impl(FILED[0])
        assert embedding is embedding
        held_for_later[id(embedding)] = embedding
        return [_item(FILED[0], embedding)]

    vector_drawer.fill(FILED, encode_many=_fake_encode_many)
    _only_the_other_loaders_empty(monkeypatch, loader)
    v1._ensure_cache()
    assert np.array_equal(v1._EMBEDDING_CACHE["correction"][0].embedding, REAL_GET(FILED[0]))


def test_cosine_keeps_its_old_answers_for_a_missing_or_zero_vector():
    real = _fake_encode_many(["anything"])[0]
    assert v1._cosine(np.zeros(384, dtype=np.float32), real) == 0.0
    assert v1._cosine(None, real) == 0.0


def test_a_loader_that_raises_leaves_no_half_filled_cache_and_the_mode_restored(monkeypatch):
    # Before, a loader failing midway left the lanes loaded so far in the cache, and every later call took that
    # half for the whole. Now nothing is cached, the next call tries again, and the mode is back on the drawer.
    _install_lane(monkeypatch, FILED)

    def broken():
        raise RuntimeError("the knowledge store is unreadable")

    monkeypatch.setattr(v1, "_load_knowledge", broken)
    with pytest.raises(RuntimeError):
        v1._ensure_cache()
    assert v1._EMBEDDING_CACHE == {}
    assert v1._MODE == "drawer"


def test_texts_across_the_drawers_chunk_boundary_all_resolve(monkeypatch):
    # The drawer lookup works in chunks of 500 keys: more than two chunks, both sides of each edge.
    many = [f"a memory in the long lane number {i}" for i in range(1001)]
    vector_drawer.fill(many, encode_many=_fake_encode_many)
    _install_lane(monkeypatch, many)
    v1._ensure_cache()
    assert [i.content for i in v1._EMBEDDING_CACHE["correction"]] == many
    assert v1.lane_state()["missing"] == 0


def test_two_items_with_the_same_text_both_get_their_vector(monkeypatch):
    vector_drawer.fill(["twin"], encode_many=_fake_encode_many)
    _install_lane(monkeypatch, ["twin", "twin"])
    v1._ensure_cache()
    items = v1._EMBEDDING_CACHE["correction"]
    assert len(items) == 2
    assert np.array_equal(items[0].embedding, items[1].embedding)


def test_asking_for_one_text_outside_a_load_still_works_as_before():
    vector_drawer.fill(["alpha"], encode_many=_fake_encode_many)
    assert np.array_equal(v1._embed_text_impl("alpha"), REAL_GET("alpha"))
    assert v1._embed_text_impl("never filed") is None
    assert v1.lane_state()["missing"] == 1
