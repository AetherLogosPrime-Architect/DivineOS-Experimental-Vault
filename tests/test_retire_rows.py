"""Retiring closed correction rows: verified before anything leaves, undoable, and never silent.

Real temporary sqlite stores with the real schema; nothing mocked (walk-94edfc8b0802).
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest

from divineos.core import retire_rows as rr

SCHEMA = """CREATE TABLE andrew_corrections (
    id INTEGER PRIMARY KEY, timestamp REAL NOT NULL, correction_text TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'OPEN', integrated_at REAL, integration_evidence TEXT,
    deferred_reason TEXT, unblock_condition TEXT, his_words TEXT, source TEXT, carrier TEXT,
    read_count INTEGER DEFAULT 0, verification_state TEXT, held_reason TEXT, held_confirmed_by TEXT)"""

RECEIPTS = """# Retirements

| Date | What | Why | Where it is now | To get it back | State |
|---|---|---|---|---|---|
| 2026-11-11 | This file begins | note | `docs/archives/RETIREMENTS.md` | n/a | open |
"""


def make_store(tmp_path: Path) -> Path:
    db = tmp_path / "andrew_corrections.db"
    con = sqlite3.connect(db)
    con.execute(SCHEMA)
    rows = [
        (1, 1.0, "open one", "OPEN", None, None),
        (
            2,
            2.0,
            "he said: it keeps happening",
            "INTEGRATED",
            5.0,
            "scripts/verify_push_landed.py holds it",
        ),
        (
            3,
            3.0,
            "a pasted notice, em dash — here",
            "MISFILED",
            6.0,
            "MISFILED -- belongs in: the PR event log",
        ),
        (4, 4.0, "deferred one", "DEFERRED", None, None),
        (
            5,
            5.0,
            "his hardest words, kept whole",
            "INTEGRATED",
            7.0,
            "the gate in core/x.py stops it",
        ),
    ]
    for r in rows:
        con.execute(
            "INSERT INTO andrew_corrections (id,timestamp,correction_text,status,integrated_at,integration_evidence)"
            " VALUES (?,?,?,?,?,?)",
            r,
        )
    con.commit()
    con.close()
    return db


def ids(db: Path) -> list[int]:
    con = sqlite3.connect(db)
    try:
        return [r[0] for r in con.execute("SELECT id FROM andrew_corrections ORDER BY id")]
    finally:
        con.close()


def run_args(tmp_path: Path, **over):
    receipts = tmp_path / "RETIREMENTS.md"
    if not receipts.exists():
        receipts.write_text(RECEIPTS, encoding="utf-8")
    args = dict(
        seat="aether",
        archive_dir=tmp_path / "archives",
        receipts_path=receipts,
        snapshot_dir=tmp_path / "snap",
        stamp="2026-11-11",
    )
    args.update(over)
    return args


def closed_rows(db: Path) -> list[dict]:
    con = sqlite3.connect(db)
    try:
        return rr.pick_closed(con)
    finally:
        con.close()


def test_pick_closed_takes_only_integrated_and_misfiled(tmp_path):
    db = make_store(tmp_path)
    assert [r["id"] for r in closed_rows(db)] == [2, 3, 5]


def test_a_row_without_its_proof_refuses_the_whole_run_and_writes_nothing(tmp_path):
    db = make_store(tmp_path)
    con = sqlite3.connect(db)
    con.execute("UPDATE andrew_corrections SET integration_evidence='' WHERE id=2")
    con.execute("UPDATE andrew_corrections SET integration_evidence='MISFILED' WHERE id=3")
    con.commit()
    con.close()
    with pytest.raises(rr.RetireError) as exc:
        rr.retire(db, **run_args(tmp_path))
    assert "2" in str(exc.value) and "3" in str(exc.value)
    assert ids(db) == [1, 2, 3, 4, 5]
    assert not (tmp_path / "archives").exists()
    assert not (tmp_path / "snap").exists()


def test_an_older_format_misfile_note_that_says_why_counts_as_proof_and_a_bare_word_does_not(
    tmp_path,
):
    # Two real rows (#398, #591 in the live store) were misfiled before the command's "belongs in:" wording
    # existed, with a long dated note saying why. They are proven; the bare word MISFILED is not.
    db = make_store(tmp_path)
    con = sqlite3.connect(db)
    con.execute(
        "UPDATE andrew_corrections SET integration_evidence=? WHERE id=3",
        (
            "MISFILED 2026-09-27: a test filing I made while probing the gate; not his words and not a job.",
        ),
    )
    con.commit()
    rows = rr.pick_closed(con)
    con.close()
    assert rr.unproven(rows) == []
    con = sqlite3.connect(db)
    con.execute("UPDATE andrew_corrections SET integration_evidence='MISFILED' WHERE id=3")
    con.commit()
    rows = rr.pick_closed(con)
    con.close()
    assert rr.unproven(rows) == [3]


def test_a_full_run_moves_exactly_the_verified_rows_and_leaves_the_rest(tmp_path):
    db = make_store(tmp_path)
    out = rr.retire(db, **run_args(tmp_path))
    assert ids(db) == [1, 4]  # open and deferred stay
    assert out["retired"] == 3
    archive = Path(out["archive"])
    assert archive.exists() and "andrew_corrections_closed_aether_2026-11-11" in archive.name
    text = archive.read_text(encoding="utf-8")
    assert "his hardest words, kept whole" in text and "—" in text
    snap = sqlite3.connect(out["snapshot"])
    try:
        assert snap.execute("SELECT count(*) FROM andrew_corrections").fetchone()[0] == 5
    finally:
        snap.close()
    receipts = (tmp_path / "RETIREMENTS.md").read_text(encoding="utf-8")
    assert "3 closed corrections" in receipts and receipts.rstrip().splitlines()[-1].endswith(
        "open |"
    )


def test_skipped_ids_stay_in_the_store_and_the_receipt_counts_only_what_moved(tmp_path):
    # The stopgap until `reopen` exists: closes that were read and do not hold stay out of the move.
    db = make_store(tmp_path)
    out = rr.retire(db, **run_args(tmp_path), skip_ids={3})
    assert ids(db) == [1, 3, 4]  # 3 was skipped; 2 and 5 moved
    assert out["retired"] == 2 and out["skipped"] == [3]
    assert "2 closed corrections" in (tmp_path / "RETIREMENTS.md").read_text(encoding="utf-8")
    assert "his hardest words, kept whole" in Path(out["archive"]).read_text(encoding="utf-8")
    assert "a pasted notice" not in Path(out["archive"]).read_text(encoding="utf-8")


def test_a_skip_of_an_id_that_is_not_closed_is_said_not_silently_ignored(tmp_path):
    db = make_store(tmp_path)
    out = rr.retire(db, **run_args(tmp_path), dry_run=True, skip_ids={1, 3, 99})
    assert out["would_retire"] == 2  # 3 skipped; 1 is OPEN, 99 does not exist
    assert out["skipped"] == [3] and out["skip_not_closed"] == [1, 99]


def test_dry_run_changes_nothing_and_says_what_it_would_do(tmp_path):
    db = make_store(tmp_path)
    out = rr.retire(db, **run_args(tmp_path), dry_run=True)
    assert out["retired"] == 0 and out["would_retire"] == 3
    assert ids(db) == [1, 2, 3, 4, 5]
    assert not (tmp_path / "archives").exists() and not (tmp_path / "snap").exists()
    assert "3 closed corrections" not in (tmp_path / "RETIREMENTS.md").read_text(encoding="utf-8")


def test_a_truncated_archive_is_refused_even_with_the_right_header(tmp_path):
    db = make_store(tmp_path)
    rows = closed_rows(db)
    path = tmp_path / "a.md"
    rr.write_archive(rows, path, seat="aether", stamp="2026-11-11")
    blocks = path.read_text(encoding="utf-8").split("\n### ")
    path.write_text("\n### ".join(blocks[:-1]), encoding="utf-8")  # drop the last row
    with pytest.raises(rr.RetireError):
        rr.verify_archive(path, rows)


def test_a_cut_archive_whose_count_line_was_also_fixed_is_still_refused(tmp_path):
    db = make_store(tmp_path)
    rows = closed_rows(db)
    path = tmp_path / "a.md"
    rr.write_archive(rows, path, seat="aether", stamp="2026-11-11")
    blocks = path.read_text(encoding="utf-8").split("\n### ")
    cut = "\n### ".join(blocks[:-1]).replace("<!-- rows: 3 -->", "<!-- rows: 2 -->")
    path.write_text(cut, encoding="utf-8")
    assert (
        len(rr.read_archive(path)) == 2
    )  # the file now agrees with itself; only the store can disagree
    with pytest.raises(rr.RetireError) as exc:
        rr.verify_archive(path, rows)
    assert "missing" in str(exc.value)


def test_an_altered_row_in_the_archive_is_refused(tmp_path):
    db = make_store(tmp_path)
    rows = closed_rows(db)
    path = tmp_path / "a.md"
    rr.write_archive(rows, path, seat="aether", stamp="2026-11-11")
    path.write_text(
        path.read_text(encoding="utf-8").replace("it keeps happening", "it never happened"),
        encoding="utf-8",
    )
    with pytest.raises(rr.RetireError):
        rr.verify_archive(path, rows)


def test_verify_returns_the_ids_it_proved(tmp_path):
    db = make_store(tmp_path)
    rows = closed_rows(db)
    path = tmp_path / "a.md"
    rr.write_archive(rows, path, seat="aether", stamp="2026-11-11")
    assert rr.verify_archive(path, rows) == {2, 3, 5}


def test_a_row_reopened_after_it_was_picked_is_not_deleted(tmp_path):
    # Aria's finding 1, which she RAN on a copy of her store: the invariant was true at pick time, not at delete time.
    db = make_store(tmp_path)
    rows = closed_rows(db)
    other = sqlite3.connect(db)
    other.execute(
        "UPDATE andrew_corrections SET status='OPEN', correction_text='reopened, new words' WHERE id=2"
    )
    other.commit()
    other.close()
    con = sqlite3.connect(db)
    removed, changed = rr.remove_rows(con, rows)
    con.commit()
    con.close()
    assert removed == {3, 5} and changed == {2}
    assert ids(db) == [1, 2, 4]  # the reopened row stayed, with its new words
    con = sqlite3.connect(db)
    try:
        assert con.execute("SELECT correction_text FROM andrew_corrections WHERE id=2").fetchone()[
            0
        ] == ("reopened, new words")
    finally:
        con.close()


def test_a_run_aborts_whole_when_a_row_changes_between_verify_and_removal(tmp_path):
    # The same race inside retire(): nothing moves, no archive is left behind, and the error names the row.
    db = make_store(tmp_path)
    real_verify = rr.verify_archive

    def verify_then_reopen(path, rows):
        proved = real_verify(path, rows)
        other = sqlite3.connect(db)
        other.execute("UPDATE andrew_corrections SET status='OPEN' WHERE id=5")
        other.commit()
        other.close()
        return proved

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(rr, "verify_archive", verify_then_reopen)
        with pytest.raises(rr.RetireError) as exc:
            rr.retire(db, **run_args(tmp_path))
    assert "5" in str(exc.value) and "changed" in str(exc.value)
    assert ids(db) == [1, 2, 3, 4, 5]
    assert "3 closed corrections" not in (tmp_path / "RETIREMENTS.md").read_text(encoding="utf-8")
    assert not list((tmp_path / "archives").glob("*.md"))


def test_a_failed_commit_takes_the_receipt_line_back_out(tmp_path):
    # Aria's finding 2: the receipt must not say a retirement happened that did not.
    db = make_store(tmp_path)
    receipts = tmp_path / "RETIREMENTS.md"
    receipts.write_text(RECEIPTS, encoding="utf-8")
    real_connect = sqlite3.connect

    class FailingCommit:
        def __init__(self, con):
            self._con = con

        def commit(self):
            raise sqlite3.OperationalError("disk is full")

        def __getattr__(self, name):
            return getattr(self._con, name)

    made = []

    def connect(*a, **k):
        con = real_connect(*a, **k)
        made.append(1)
        # only the first connection is retire()'s own (the one that commits); the snapshot opens real ones
        return FailingCommit(con) if len(made) == 1 else con

    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(rr.sqlite3, "connect", connect)
        with pytest.raises(rr.RetireError):
            rr.retire(db, **run_args(tmp_path))
    assert ids(db) == [1, 2, 3, 4, 5]
    assert receipts.read_text(encoding="utf-8") == RECEIPTS


def test_an_edited_json_line_in_the_archive_is_refused_on_restore(tmp_path):
    # Aria's finding 3: the header promised a hash check on restore that the code did not make.
    db = make_store(tmp_path)
    out = rr.retire(db, **run_args(tmp_path))
    archive = Path(out["archive"])
    archive.write_text(
        archive.read_text(encoding="utf-8").replace('"status": "MISFILED"', '"status": "OPEN"'),
        encoding="utf-8",
    )
    with pytest.raises(rr.RetireError):
        rr.restore(db, archive)
    assert ids(db) == [1, 4]  # nothing was put back from an altered file


def test_an_edited_readable_block_is_refused_by_verification(tmp_path):
    # Aria's finding 4: the part a person opens must be the part that was verified.
    db = make_store(tmp_path)
    rows = closed_rows(db)
    path = tmp_path / "a.md"
    rr.write_archive(rows, path, seat="aether", stamp="2026-11-11")
    text = path.read_text(encoding="utf-8")
    block_start = text.index(
        "**His words and the account, as filed:**\n\nhis hardest words, kept whole"
    )
    path.write_text(
        text[:block_start]
        + text[block_start:].replace("his hardest words, kept whole", "softened words", 1),
        encoding="utf-8",
    )
    with pytest.raises(rr.RetireError) as exc:
        rr.verify_archive(path, rows)
    assert "readable" in str(exc.value)


def test_dead_pointers_lists_path_like_evidence_that_no_longer_resolves(tmp_path):
    repo = tmp_path / "repo"
    (repo / "scripts").mkdir(parents=True)
    (repo / "scripts" / "alive.py").write_text("x", encoding="utf-8")
    rows = [
        {"id": 10, "status": "INTEGRATED", "integration_evidence": "scripts/alive.py holds it"},
        {"id": 11, "status": "INTEGRATED", "integration_evidence": "scripts/gone.py holds it"},
        {
            "id": 12,
            "status": "INTEGRATED",
            "integration_evidence": "the gate stops it, said in plain words",
        },
        {
            "id": 13,
            "status": "MISFILED",
            "integration_evidence": "MISFILED -- belongs in: the PR event log",
        },
    ]
    assert rr.dead_pointers(rows, repo) == {11: ["scripts/gone.py"]}


def test_a_jsonl_pointer_is_not_cut_to_json_and_a_real_one_is_not_flagged(tmp_path, monkeypatch):
    # Aria ran it on my store: 91 of the 117 flagged rows cited one file, ~/.divineos/...jsonl, which EXISTS. The
    # pattern ended in ".json" with no boundary, matched the front of ".jsonl", and called a real file dead.
    assert rr._PATH_LIKE.findall("see scripts/a.jsonl and scripts/b.json too") == [
        "scripts/a.jsonl",
        "scripts/b.json",
    ]
    home = tmp_path / "home"
    (home / ".divineos").mkdir(parents=True)
    (home / ".divineos" / "notes.jsonl").write_text("x", encoding="utf-8")
    monkeypatch.setattr(rr.Path, "home", staticmethod(lambda: home))
    rows = [
        {
            "id": 1,
            "status": "INTEGRATED",
            "integration_evidence": "moved to ~/.divineos/notes.jsonl",
        },
        {
            "id": 2,
            "status": "INTEGRATED",
            "integration_evidence": "moved to ~/.divineos/gone.jsonl",
        },
    ]
    assert rr.dead_pointers(rows, tmp_path / "repo", []) == {2: ["/.divineos/gone.jsonl"]}


def test_when_one_file_carries_most_of_the_flags_the_check_says_so():
    # Aria's sanity rule: a flagged count that is mostly one file is the instrument, not the pile: look there first.
    dead = {i: ["a/one.py"] for i in range(1, 8)}
    dead[8] = ["b/two.py"]
    dead[9] = ["c/three.py"]
    assert rr.concentrated_on(dead) == ("a/one.py", 7)
    assert rr.concentrated_on({1: ["a.py"], 2: ["b.py"], 3: ["c.py"]}) is None
    assert rr.concentrated_on({}) is None


def test_a_file_that_moved_is_moved_not_dead_when_exactly_one_tracked_file_has_its_name(tmp_path):
    # Aria's idea, from her #309 (a renamed exploration file): a pointer whose basename matches exactly one
    # tracked file under another folder is "moved". Two matches are ambiguous and stay flagged.
    rows = [
        {
            "id": 1,
            "status": "INTEGRATED",
            "integration_evidence": "old/place/gate_notes.md holds it",
        },
        {"id": 2, "status": "INTEGRATED", "integration_evidence": "old/place/common.py holds it"},
    ]
    tracked = ["docs/gate_notes.md", "a/common.py", "b/common.py"]
    assert rr.dead_pointers(rows, tmp_path, tracked) == {2: ["old/place/common.py"]}


def test_an_abbreviated_pointer_resolves_through_the_repos_real_file_list(tmp_path):
    # Found on the live store: 121 of 426 closes were flagged, many of them short forms of real files
    # ("cli/__init__.py" for "src/divineos/cli/__init__.py"). A check that cries wolf on a quarter of the pile
    # teaches me to ignore it, so a pointer resolves if any tracked file ends with it.
    rows = [
        {"id": 1, "status": "INTEGRATED", "integration_evidence": "cli/__init__.py registers it"},
        {
            "id": 2,
            "status": "INTEGRATED",
            "integration_evidence": "cli/never_existed.py registers it",
        },
    ]
    tracked = ["src/divineos/cli/__init__.py", "src/divineos/core/ledger.py"]
    assert rr.dead_pointers(rows, tmp_path, tracked) == {2: ["cli/never_existed.py"]}


def test_a_snapshot_that_cannot_be_made_stops_the_run_with_the_store_intact(tmp_path):
    db = make_store(tmp_path)
    blocker = tmp_path / "snap"
    blocker.write_text("a file where a directory must go", encoding="utf-8")
    with pytest.raises(rr.RetireError):
        rr.retire(db, **run_args(tmp_path))
    assert ids(db) == [1, 2, 3, 4, 5]


def test_a_receipt_that_cannot_be_written_rolls_the_removal_back(tmp_path):
    db = make_store(tmp_path)
    with pytest.raises(rr.RetireError):
        rr.retire(
            db, **run_args(tmp_path, receipts_path=tmp_path / "no_such_dir" / "RETIREMENTS.md")
        )
    assert ids(db) == [1, 2, 3, 4, 5]


def test_restore_puts_the_rows_back_exactly_and_refuses_an_id_already_there(tmp_path):
    db = make_store(tmp_path)
    before = closed_rows(db)
    out = rr.retire(db, **run_args(tmp_path))
    assert rr.restore(db, Path(out["archive"])) == 3
    assert ids(db) == [1, 2, 3, 4, 5]
    assert closed_rows(db) == before
    with pytest.raises(rr.RetireError):
        rr.restore(db, Path(out["archive"]))  # ids are back; a second restore must not duplicate


def test_archived_words_do_not_come_back_through_the_briefing_pointer(tmp_path):
    # Shannon (walk-94edfc8b0802): his hurt must not re-enter my head through a side door. The attic line reads
    # the receipts only; a phrase that sits in the archive file beside them must never appear in it.
    from divineos.core import attic_pointer

    db = make_store(tmp_path)
    out = rr.retire(db, **run_args(tmp_path))
    assert "his hardest words, kept whole" in Path(out["archive"]).read_text(encoding="utf-8")
    receipts = tmp_path / "RETIREMENTS.md"
    for text in (attic_pointer.format_for_briefing(receipts), attic_pointer.one_line(receipts)):
        assert "his hardest words" not in text and "it keeps happening" not in text


def test_the_archive_header_says_his_words_are_kept_whole_and_tallies_nothing(tmp_path):
    db = make_store(tmp_path)
    path = tmp_path / "a.md"
    rr.write_archive(closed_rows(db), path, seat="aether", stamp="2026-11-11")
    head = path.read_text(encoding="utf-8")[:1500].lower()
    assert "kept whole" in head
    assert "no tally" in head
    assert "worst" not in head
