"""The memory link timed out on about one of Dad's messages in five when the machine was busy.
Measured 2026-11-10: the lane read was 1.3 s of one-by-one drawer lookups (6,801 queries) where
one query for the whole drawer takes 0.03 s. The link now reads the drawer once per load and looks
items up in memory. What he is shown must not change: same vectors, same misses counted, an
unreadable drawer still recorded and never read as an empty one."""

import sqlite3
from pathlib import Path

import numpy as np
import pytest

from divineos.core import memory_linkage_retriever as mlr
from divineos.core import vector_drawer as vd


def _fake_encode(batch: list[str]):
    return np.array([[float(len(t)), 1.0, 2.0, 3.0] for t in batch], dtype=np.float32)


@pytest.fixture()
def drawer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "vectors.db"
    monkeypatch.setenv(vd._OVERRIDE_ENV, str(path))
    vd.fill(["alpha text", "beta text"], encode_many=_fake_encode)
    monkeypatch.setattr(vd, "_READER", None)
    monkeypatch.setattr(mlr, "_DRAWER_ALL", None, raising=False)
    monkeypatch.setattr(mlr, "_MODE", "drawer")
    mlr._LANE_STATE.update(missing=0, drawer_error=None)
    return path


def test_all_vectors_returns_every_stored_vector_by_key(drawer: Path) -> None:
    got = vd.all_vectors()
    assert set(got) == {vd.key("alpha text"), vd.key("beta text")}
    assert np.array_equal(got[vd.key("alpha text")], _fake_encode(["alpha text"])[0])


def test_an_unreadable_drawer_raises_it_never_looks_empty(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv(vd._OVERRIDE_ENV, str(tmp_path))  # a folder, not a database
    with pytest.raises(sqlite3.Error):
        vd.all_vectors()


def test_the_link_never_reads_the_whole_drawer(drawer: Path, monkeypatch) -> None:
    """2026-11-28: this used to pin the opposite (one read of the WHOLE drawer, then lookups in memory). Aria's
    letter passages put 62,360 vectors (130 MB) in her drawer, so reading all of it would cost every hook process
    that much; the lanes now ask only for the texts they need, in one batch (see
    test_the_memory_link_reads_its_lanes_in_one_query.py). What is pinned here is that nothing reads it all."""

    def boom():
        raise AssertionError("the whole drawer must not be read into every hook process")

    monkeypatch.setattr(vd, "all_vectors", boom)
    assert mlr._embed_text_impl("alpha text") is not None
    assert mlr._embed_text_impl("beta text") is not None
    assert mlr._vectors_now(["alpha text", "beta text"])[0] is not None


def test_control_the_vector_is_identical_to_the_one_by_one_read(drawer: Path) -> None:
    one_by_one = vd.get("alpha text")
    in_memory = mlr._embed_text_impl("alpha text")
    assert np.array_equal(one_by_one, in_memory)


def test_a_text_with_no_stored_vector_is_still_counted_missing(drawer: Path) -> None:
    assert mlr._embed_text_impl("never stored") is None
    assert mlr._LANE_STATE["missing"] == 1


def test_an_unreadable_drawer_is_recorded_not_read_as_empty(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv(vd._OVERRIDE_ENV, str(tmp_path))
    monkeypatch.setattr(vd, "_READER", None)
    monkeypatch.setattr(mlr, "_DRAWER_ALL", None, raising=False)
    monkeypatch.setattr(mlr, "_MODE", "drawer")
    mlr._LANE_STATE.update(missing=0, drawer_error=None)
    assert mlr._embed_text_impl("alpha text") is None
    assert mlr._LANE_STATE["drawer_error"]


# RETIRED 2026-11-28 (reason written, not deleted quietly): test_warm_drops_the_in_memory_copy_it_just_made_stale.
# It pinned that warm() clears the in-memory copy of the whole drawer. There is no such copy any more, so there is
# nothing to go stale; what it protected (a load after warm() sees the vectors warm() just wrote) is pinned by
# test_each_fresh_load_rereads_the_drawer below, which still runs.


def test_each_fresh_load_rereads_the_drawer(drawer: Path, monkeypatch) -> None:
    """A load after warm() must see vectors warm() just wrote."""
    mlr._embed_text_impl("alpha text")  # loads the drawer into memory
    vd.fill(["gamma text"], encode_many=_fake_encode)
    monkeypatch.setattr(mlr, "_EMBEDDING_CACHE", {})
    for name in (
        "_load_corrections",
        "_load_knowledge",
        "_load_wall",
        "_load_exploration",
        "_load_letters",
        "_load_worklist",
        "_load_moments",
    ):
        monkeypatch.setattr(mlr, name, lambda: [])
    mlr._ensure_cache()
    assert mlr._embed_text_impl("gamma text") is not None
