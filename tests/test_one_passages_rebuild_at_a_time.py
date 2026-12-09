"""Only one letter-passages rebuild runs at a time per seat; a second says it skipped and a dead lock is reclaimed.

2026-12-09: at the end of the day's auto-cycle the sleep phase memory_link_refill failed with "table passages
already exists" and linkage_warm with a PermissionError, three seconds apart. The index is per seat with nothing
left over afterwards, so it was two builders in one seat at the same moment, both writing the same `.new` files.
Walk walk-25055d091ab2. A skip is a NAMED result (`skipped`), never a zero, so a skipped build cannot read as a clean
rebuild.
"""

from __future__ import annotations

import os
import time

import pytest

from divineos.core import letter_passages as lp


@pytest.fixture(autouse=True)
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(lp, "_dir", lambda: tmp_path)
    return tmp_path


def _held_by(pid: int, age: float = 0.0):
    path = lp._lock_path()
    path.write_text(str(pid), encoding="utf-8")
    old = time.time() - age
    os.utime(path, (old, old))


def test_an_uncontended_build_runs_and_leaves_no_lock(monkeypatch, tmp_path):
    ran = []
    monkeypatch.setattr(
        lp, "_build_locked", lambda progress, roots: ran.append(1) or {"letters": 0}
    )
    result = lp.build()
    assert ran == [1] and result == {"letters": 0} and "skipped" not in result
    assert not lp._lock_path().exists()


def test_a_second_build_while_one_is_live_skips_and_says_so(monkeypatch):
    _held_by(os.getpid())
    monkeypatch.setattr(lp, "_build_locked", lambda progress, roots: pytest.fail("must not run"))
    result = lp.build()
    assert "skipped" in result and "another build" in result["skipped"]


def test_a_lock_whose_process_is_gone_is_reclaimed(monkeypatch):
    _held_by(2_000_000_000)  # no such process
    monkeypatch.setattr(lp, "_build_locked", lambda progress, roots: {"letters": 1})
    assert lp.build() == {"letters": 1}
    assert not lp._lock_path().exists()


def test_a_lock_older_than_the_limit_is_reclaimed_even_when_its_pid_looks_alive(monkeypatch):
    _held_by(os.getpid(), age=lp._LOCK_MAX_AGE_S + 60)
    monkeypatch.setattr(lp, "_build_locked", lambda progress, roots: {"letters": 2})
    assert lp.build() == {"letters": 2}


def test_a_failed_build_releases_the_lock(monkeypatch):
    def boom(progress, roots):
        raise RuntimeError("build broke")

    monkeypatch.setattr(lp, "_build_locked", boom)
    with pytest.raises(RuntimeError):
        lp.build()
    assert not lp._lock_path().exists(), "a failed build must not strand the lock"


def test_a_lock_file_that_cannot_be_read_counts_as_held_not_as_free(monkeypatch):
    path = lp._lock_path()
    path.write_text("not a pid", encoding="utf-8")
    monkeypatch.setattr(lp, "_build_locked", lambda progress, roots: pytest.fail("must not run"))
    assert "skipped" in lp.build()


def test_two_claimers_cannot_both_hold_the_lock():
    assert lp._claim_lock() is True
    assert lp._claim_lock() is False
    lp._release_lock()
    assert lp._claim_lock() is True
    lp._release_lock()
