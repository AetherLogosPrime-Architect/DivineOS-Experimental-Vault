"""The house backup must cover BOTH seats' databases, and a destroyed file must come back from it.

2026-11-24. The drill Dad asked for ("one of you will enter the chamber, feel around and test the exits") found
that scripts/backup_substrate.py read only ~/.divineos/data, one seat's databases. The other seat lives in
~/.divineos-aria, so a restore from the backup brought back nothing of hers, and the name `andrew_corrections.db`
made the dry run look covered when the file it would have copied was a different, 4 KB, stale object. Written
before the change. Every database here is a FAKE one in tmp_path: nothing real is read, damaged or restored.
"""

import importlib.util
import sqlite3
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "backup_substrate.py"
_spec = importlib.util.spec_from_file_location("backup_substrate_under_test", SCRIPT)
bs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bs)


def _make_db(path: Path, marker: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.execute("CREATE TABLE t (v TEXT)")
        conn.execute("INSERT INTO t VALUES (?)", (marker,))
        conn.commit()
    finally:
        conn.close()


def _read(path: Path) -> str:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return conn.execute("SELECT v FROM t").fetchone()[0]
    finally:
        conn.close()


@pytest.fixture()
def home(tmp_path):
    """A fake home with two seats, with a same-named family.db in each and different content."""
    h = tmp_path / "home"
    _make_db(h / ".divineos" / "data" / "knowledge.db", "his knowledge")
    _make_db(h / ".divineos" / "data" / "family.db", "his family")
    _make_db(h / ".divineos-aria" / "andrew_corrections.db", "her 453 rows")
    _make_db(h / ".divineos-aria" / "data" / "family.db", "her family")
    return h


def test_the_sources_cover_both_seats_and_name_whose_each_one_is(home):
    sources = bs.seat_db_sources(home)
    found = {(group, p.name) for group, p in sources}
    assert ("home_divineos_data", "knowledge.db") in found
    assert ("home_divineos-aria", "andrew_corrections.db") in found, (
        "her top-level databases must be covered"
    )
    assert ("home_divineos-aria_data", "family.db") in found, "her data databases must be covered"


def test_two_family_dbs_never_share_a_group_so_one_cannot_overwrite_the_other(home):
    groups = [g for g, p in bs.seat_db_sources(home) if p.name == "family.db"]
    assert len(groups) == 2 and len(set(groups)) == 2


def test_a_seat_that_is_not_there_contributes_nothing_and_does_not_crash(tmp_path):
    h = tmp_path / "lonely"
    _make_db(h / ".divineos" / "data" / "knowledge.db", "his knowledge")
    sources = bs.seat_db_sources(h)
    assert [p.name for _, p in sources] == ["knowledge.db"]


def test_destroy_and_restore_brings_every_file_of_both_seats_back(home, tmp_path):
    backup = tmp_path / "backup"
    sources = bs.seat_db_sources(home)
    rows = bs.snapshot_databases(backup, sources, dry=False)
    assert all(r["integrity"] == "ok" for r in rows)

    # destroy: delete one of hers, overwrite one of his with garbage
    (home / ".divineos-aria" / "andrew_corrections.db").unlink()
    (home / ".divineos" / "data" / "knowledge.db").write_bytes(b"this is not a database at all")

    restored = bs.restore_databases(backup, home)
    assert len(restored) == 4
    assert _read(home / ".divineos-aria" / "andrew_corrections.db") == "her 453 rows"
    assert _read(home / ".divineos" / "data" / "knowledge.db") == "his knowledge"
    assert _read(home / ".divineos-aria" / "data" / "family.db") == "her family"
    assert _read(home / ".divineos" / "data" / "family.db") == "his family"


def test_restore_keeps_the_damaged_file_aside_and_deletes_nothing(home, tmp_path):
    backup = tmp_path / "backup"
    bs.snapshot_databases(backup, bs.seat_db_sources(home), dry=False)
    damaged = home / ".divineos" / "data" / "knowledge.db"
    damaged.write_bytes(b"garbage the drill wrote")
    bs.restore_databases(backup, home)
    aside = list(damaged.parent.glob("knowledge.db.before-restore-*"))
    assert len(aside) == 1, "the damaged copy must be kept, not overwritten without a trace"
    assert aside[0].read_bytes() == b"garbage the drill wrote"


def test_restore_reports_a_group_it_does_not_know_instead_of_dropping_it(home, tmp_path):
    backup = tmp_path / "backup"
    bs.snapshot_databases(backup, bs.seat_db_sources(home), dry=False)
    odd = backup / "databases" / "mystery_group"
    odd.mkdir(parents=True)
    _make_db(odd / "x.db", "unknown home")
    restored = bs.restore_databases(backup, home)
    assert not any("mystery_group" in str(r) for r in restored)
    assert bs.restore_databases.last_skipped == ["mystery_group/x.db"]


def _count(path: Path) -> int:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        return conn.execute("SELECT count(*) FROM t").fetchone()[0]
    finally:
        conn.close()


def _crashed_wal_db(path: Path, rows: int) -> None:
    """A WAL-mode database copied the way a crash leaves it: db, -wal and -shm together, history unflushed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    keep = sqlite3.connect(path)
    keep.execute("PRAGMA journal_mode=WAL")
    keep.execute("PRAGMA wal_autocheckpoint=0")
    keep.execute("CREATE TABLE t (v TEXT)")
    keep.executemany("INSERT INTO t VALUES (?)", [(str(i),) for i in range(rows)])
    keep.commit()
    import shutil

    crashed = path.parent / "crash_copy"
    crashed.mkdir()
    for suffix in ("", "-wal", "-shm"):
        src = Path(str(path) + suffix)
        if src.exists():
            shutil.copy2(src, crashed / (path.name + suffix))
    keep.close()
    for suffix in ("", "-wal", "-shm"):
        Path(str(path) + suffix).unlink(missing_ok=True)
    for f in crashed.iterdir():
        f.rename(path.parent / f.name)
    crashed.rmdir()


def test_a_restore_cannot_bring_back_the_old_history_through_leftover_wal_files(tmp_path):
    """Aether's attack, proved on fake files 2026-11-24: the old -wal read against the new file gave 100 rows."""
    good_home = tmp_path / "good"
    snap_src = good_home / ".divineos" / "data" / "knowledge.db"
    snap_src.parent.mkdir(parents=True)
    conn = sqlite3.connect(snap_src)
    conn.execute("CREATE TABLE t (v TEXT)")
    conn.executemany("INSERT INTO t VALUES (?)", [(str(i),) for i in range(10)])
    conn.commit()
    conn.close()
    backup = tmp_path / "backup"
    bs.snapshot_databases(backup, bs.seat_db_sources(good_home), dry=False)

    live = tmp_path / "live"
    _crashed_wal_db(live / ".divineos" / "data" / "knowledge.db", rows=100)
    assert (live / ".divineos" / "data" / "knowledge.db-wal").exists(), (
        "the drill needs a real leftover -wal"
    )
    bs.restore_databases(backup, live)

    restored = live / ".divineos" / "data" / "knowledge.db"
    assert _count(restored) == 10, (
        "the restored database must hold the snapshot's history, not the crashed one's"
    )
    kept = list(restored.parent.glob("knowledge.db-wal.before-restore-*"))
    assert kept, "the old -wal must be kept aside, not deleted"


def test_a_garbage_snapshot_is_refused_before_anything_is_moved(home, tmp_path):
    backup = tmp_path / "backup"
    bs.snapshot_databases(backup, bs.seat_db_sources(home), dry=False)
    victim = backup / "databases" / "home_divineos-aria" / "andrew_corrections.db"
    victim.write_bytes(b"the backup itself was damaged")
    before = {p: p.read_bytes() for _, p in bs.seat_db_sources(home)}
    with pytest.raises((SystemExit, sqlite3.DatabaseError)):
        bs.restore_databases(backup, home)
    after = {p: p.read_bytes() for _, p in bs.seat_db_sources(home)}
    assert before == after, "a damaged backup must change nothing in the live home"
    assert not list(home.rglob("*.restoring")), "no staging file may be left behind"


def test_if_one_target_cannot_be_swapped_the_ones_already_swapped_are_put_back(
    home, tmp_path, monkeypatch
):
    backup = tmp_path / "backup"
    bs.snapshot_databases(backup, bs.seat_db_sources(home), dry=False)
    (home / ".divineos" / "data" / "knowledge.db").write_bytes(b"changed after the backup")
    originals = {p: p.read_bytes() for _, p in bs.seat_db_sources(home)}
    real_rename = Path.rename

    def locked_rename(self, target):
        if self.name == "family.db" and "divineos-aria" in str(self):
            raise PermissionError("another process has this file open")
        return real_rename(self, target)

    monkeypatch.setattr(Path, "rename", locked_rename)
    with pytest.raises(PermissionError):
        bs.restore_databases(backup, home)
    monkeypatch.undo()
    assert {p: p.read_bytes() for _, p in bs.seat_db_sources(home)} == originals, (
        "half a restore must be undone"
    )


def test_a_restored_file_is_the_same_object_as_its_snapshot(home, tmp_path):
    import hashlib

    backup = tmp_path / "backup"
    bs.snapshot_databases(backup, bs.seat_db_sources(home), dry=False)
    (home / ".divineos-aria" / "andrew_corrections.db").unlink()
    bs.restore_databases(backup, home)
    snap = backup / "databases" / "home_divineos-aria" / "andrew_corrections.db"
    back = home / ".divineos-aria" / "andrew_corrections.db"
    assert (
        hashlib.sha256(snap.read_bytes()).hexdigest()
        == hashlib.sha256(back.read_bytes()).hexdigest()
    )


def test_the_dry_run_names_the_directories_it_saw_and_did_not_cover(tmp_path):
    h = tmp_path / "home"
    _make_db(h / ".divineos" / "data" / "knowledge.db", "his")
    _make_db(h / ".divineos-aria" / "x.db", "hers")
    _make_db(
        h / ".divineos-aether" / "twin.db", "an empty twin today, a hole the day it holds something"
    )
    (h / ".divineos-shared").mkdir()
    seen = dict(bs.uncovered_seat_dirs(h))
    assert ".divineos-aether" in seen and seen[".divineos-aether"] == 1
    assert ".divineos" not in seen and ".divineos-aria" not in seen, (
        "covered seats are not reported"
    )
    assert ".divineos-shared" not in seen, "the shared letters are copied separately, not a seat"


def test_a_corrupt_source_is_refused_loudly_and_never_written_as_a_good_snapshot(home, tmp_path):
    (home / ".divineos-aria" / "andrew_corrections.db").write_bytes(b"not a database")
    backup = tmp_path / "backup"
    with pytest.raises((SystemExit, sqlite3.DatabaseError)):
        bs.snapshot_databases(backup, bs.seat_db_sources(home), dry=False)
    written = list((backup / "databases" / "home_divineos-aria").glob("andrew_corrections.db"))
    assert written == [], "a failed snapshot must not leave a file that looks like a backup"
