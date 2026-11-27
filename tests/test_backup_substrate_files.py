"""The backup also holds what is NOT a database: state files, the memory notes, and the working trees.

2026-11-24. Aether made the 11-15 backup on Dad's drive by hand, copying whole folders: both homes, the memory
notes, and both working trees including everything uncommitted. The new tool took databases, the repo bundle and the
letters, so replacing the old one with it would have lost the rest. Dad: "everything in it". Written before the
change. Every file here is a FAKE in tmp_path.
"""

import importlib.util
import shutil
import sqlite3
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "backup_substrate.py"
_spec = importlib.util.spec_from_file_location("backup_substrate_files_under_test", SCRIPT)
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


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _world(tmp_path: Path):
    home = tmp_path / "home"
    _make_db(home / ".divineos-aria" / "andrew_corrections.db", "her 453 rows")
    _write(home / ".divineos-aria" / "andrew_attestation_2026-11-24.marker", "marker")
    _write(home / ".divineos-aria" / "registry" / "folders.jsonl", "{}")
    _write(home / ".divineos-aria" / "__pycache__" / "junk.pyc", "cache")
    _write(home / ".divineos" / "state.json", "his state")
    _write(home / ".claude" / "projects" / "proj-a" / "memory" / "note.md", "a memory note")
    _write(
        home / ".claude" / "projects" / "proj-a" / "other.jsonl", "a transcript, not a memory note"
    )
    tree = tmp_path / "tree"
    _write(tree / "dreams" / "aria" / "114.md", "an uncommitted dream")
    _write(tree / ".git" / "config", "git internals")
    _write(tree / ".venv" / "lib.py", "rebuildable")
    _make_db(tree / "family" / "family.db", "a repo db, snapshotted elsewhere")
    return home, tree


def test_the_file_sources_name_the_seat_files_the_memory_notes_and_the_trees(tmp_path):
    home, tree = _world(tmp_path)
    groups = {g for g, _ in bs.file_sources(home, [tree])}
    assert "files_divineos-aria" in groups and "files_divineos" in groups
    assert "claude-memory_proj-a" in groups, "the memory notes must be covered"
    assert any(g.startswith("tree_") for g in groups), (
        "a working tree's uncommitted files must be covered"
    )


def test_copying_takes_state_files_but_not_databases_caches_or_git_internals(tmp_path):
    home, tree = _world(tmp_path)
    dest = tmp_path / "dest"
    bs.copy_file_groups(dest, bs.file_sources(home, [tree]), dry=False)
    got = {p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file()}
    assert "files/files_divineos-aria/andrew_attestation_2026-11-24.marker" in got
    assert "files/files_divineos-aria/registry/folders.jsonl" in got
    assert "files/claude-memory_proj-a/note.md" in got
    assert any(g.endswith("dreams/aria/114.md") for g in got), (
        "uncommitted work in a tree must be kept"
    )
    assert not any(g.endswith(".db") for g in got), "databases are snapshotted, never plain-copied"
    assert not any("__pycache__" in g or "/.git/" in g or "/.venv/" in g for g in got)
    assert not any(g.endswith("other.jsonl") for g in got), (
        "only the memory folder, not the transcripts"
    )


def test_everything_survives_a_total_loss_through_the_one_file(tmp_path):
    home, tree = _world(tmp_path)
    folder = tmp_path / "drive" / "DivineOS-Backup" / "2026-11-24_130000"
    bs.snapshot_databases(folder, bs.seat_db_sources(home), dry=False)
    bs.copy_file_groups(folder, bs.file_sources(home, [tree]), dry=False)
    archive = bs.pack_backup(folder)
    shutil.rmtree(folder)
    shutil.rmtree(home / ".divineos-aria")
    shutil.rmtree(home / ".divineos")
    shutil.rmtree(home / ".claude")
    bs.restore_from_archive(archive, home)
    assert (home / ".divineos-aria" / "andrew_corrections.db").is_file()
    assert (
        home / ".divineos-aria" / "andrew_attestation_2026-11-24.marker"
    ).read_text() == "marker"
    assert (home / ".divineos-aria" / "registry" / "folders.jsonl").is_file()
    assert (home / ".divineos" / "state.json").read_text() == "his state"
    assert (
        home / ".claude" / "projects" / "proj-a" / "memory" / "note.md"
    ).read_text() == "a memory note"


def test_a_restored_file_that_differs_from_the_backup_is_kept_aside_not_overwritten(tmp_path):
    home, tree = _world(tmp_path)
    folder = tmp_path / "drive" / "DivineOS-Backup" / "2026-11-24_130001"
    bs.copy_file_groups(folder, bs.file_sources(home, [tree]), dry=False)
    note = home / ".claude" / "projects" / "proj-a" / "memory" / "note.md"
    note.write_text("a newer note written after the backup", encoding="utf-8")
    bs.restore_files(folder, home)
    assert note.read_text() == "a memory note"
    aside = list(note.parent.glob("note.md.before-restore-*"))
    assert len(aside) == 1 and aside[0].read_text() == "a newer note written after the backup"


def test_a_file_identical_to_the_backup_is_left_alone(tmp_path):
    home, tree = _world(tmp_path)
    folder = tmp_path / "drive" / "DivineOS-Backup" / "2026-11-24_130002"
    bs.copy_file_groups(folder, bs.file_sources(home, [tree]), dry=False)
    bs.restore_files(folder, home)
    note_dir = home / ".claude" / "projects" / "proj-a" / "memory"
    assert not list(note_dir.glob("*.before-restore-*")), "nothing identical needs moving aside"
