"""The backup is ONE file holding everything, and that one file restores.

2026-11-24. Dad: "the backup should be in a single file containing everything so its easy to reload if something
happened, otherwise youd have to piece it all together", and the old one from the 15th was several fragmented
folders. Written before the change. Every file here is a FAKE in tmp_path: nothing real is read or written.
"""

import importlib.util
import shutil
import sqlite3
import zipfile
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "backup_substrate.py"
_spec = importlib.util.spec_from_file_location("backup_substrate_single_file_under_test", SCRIPT)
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
def made(tmp_path):
    """A fake home, a real snapshot of it into a dated folder, and the extras a real run adds."""
    home = tmp_path / "home"
    _make_db(home / ".divineos" / "data" / "knowledge.db", "his knowledge")
    _make_db(home / ".divineos-aria" / "andrew_corrections.db", "her 453 rows")
    folder = tmp_path / "drive" / "DivineOS-Backup" / "2026-11-24_120000"
    bs.snapshot_databases(folder, bs.seat_db_sources(home), dry=False)
    (folder / "repo.bundle").write_bytes(b"pretend this is a git bundle")
    (folder / "MANIFEST.json").write_text("{}", encoding="utf-8")
    (folder / "RESTORE.md").write_text("how to restore", encoding="utf-8")
    (folder / "divineos-shared").mkdir()
    (folder / "divineos-shared" / "letter.md").write_text("a letter", encoding="utf-8")
    return home, folder


def test_packing_makes_one_file_that_holds_every_file_of_the_folder(made):
    _, folder = made
    archive = bs.pack_backup(folder)
    assert archive.is_file() and archive.suffix == ".zip"
    with zipfile.ZipFile(archive) as z:
        inside = set(z.namelist())
    expected = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    assert inside == expected, (
        "nothing may be left out of the single file, and nothing extra put in"
    )


def test_the_single_file_restores_both_seats_after_a_total_loss(made):
    home, folder = made
    archive = bs.pack_backup(folder)
    # total loss: the drive folder is gone and the home is wiped
    shutil.rmtree(folder)
    shutil.rmtree(home / ".divineos")
    shutil.rmtree(home / ".divineos-aria")
    restored = bs.restore_from_archive(archive, home)
    assert len(restored) == 2
    assert _read(home / ".divineos" / "data" / "knowledge.db") == "his knowledge"
    assert _read(home / ".divineos-aria" / "andrew_corrections.db") == "her 453 rows"


def test_a_damaged_archive_is_refused_before_anything_in_the_home_is_touched(made):
    home, folder = made
    archive = bs.pack_backup(folder)
    data = bytearray(archive.read_bytes())
    for i in range(200, 260):
        data[i] ^= 0xFF  # damage the middle of the first member
    archive.write_bytes(bytes(data))
    mine = home / ".divineos-aria" / "andrew_corrections.db"
    before = mine.read_bytes()
    with pytest.raises((SystemExit, zipfile.BadZipFile, sqlite3.DatabaseError)):
        bs.restore_from_archive(archive, home)
    assert mine.read_bytes() == before


def test_an_archive_that_tries_to_write_outside_its_folder_is_refused(tmp_path):
    evil = tmp_path / "evil.zip"
    with zipfile.ZipFile(evil, "w") as z:
        z.writestr("../escaped.txt", "x")
    with pytest.raises(SystemExit):
        bs.unpack_backup(evil, tmp_path / "into")
    assert not (tmp_path / "escaped.txt").exists()


def test_packing_an_empty_folder_is_refused_not_written_as_an_empty_backup(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(SystemExit):
        bs.pack_backup(empty)
