"""Closed correction rows leave the live store for a verified archive, with a receipt, and can come back.

MINE, I built it, and why. Dad, 2026-11-11: the attic is "where you store older stuff you want to remove from
the system but not delete, so nothing is lost but you are also not living in a cluttered mess"; and "a note and
link tied to the pruning actions itself, that way you dont get nervous". The move was a hand-made, multi-step act
(write the file, count it, remove the rows, write the receipt), so each step could be forgotten or done half-way.
This does all of it in one order, or none of it. Design: docs/drafts/retire_closed_rows_with_a_receipt_and_a_pointer_draft_2026-11-11.md
(walk-94edfc8b0802, nine lenses; the findings are the invariants below).

THE INVARIANT (Dijkstra): a row leaves the store only if it is in the archive file, byte-identical, at the
moment it leaves. ``remove_rows`` is handed the set that ``verify_archive`` PROVED, never the list that was
picked. The proof is the row's own content read back from the file, not a count (Schneier): a truncated or
altered file with the right number of rows is refused.

THE ORDER, stopping at the first failure with nothing removed: pick, refuse any row with no proof of its close
(Dillahunty), snapshot the whole store and open the snapshot, write the archive, verify it, then in ONE
transaction remove the verified rows and write the receipt; if the receipt cannot be written the removal is
rolled back. Restore puts the rows back from the archive the same way (Deming: a retirement with no tested undo is
the nervous kind).

WHAT IT DOES NOT DO, stated so it is not mistaken for done: it does not re-judge whether a close was right, only
that the proof of it is present; it does not touch OPEN, DEFERRED or HELD rows; it is for the corrections store
only, never the ledger or the knowledge store, which keep their rows and supersede. The archive wording says his
words are kept whole and nothing is counted against him (Tannen): he does not want to be remembered for his hurt
and does not want it forgotten that he is human.
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
from pathlib import Path

CLOSED_STATUSES = ("INTEGRATED", "MISFILED")
_ROW_OPEN = "<!-- row-json: "
_ROW_CLOSE = " -->"
_COUNT_OPEN = "<!-- rows: "
_OLDER_NOTE_MIN = 40  # a bare "MISFILED" or a few words is not a reason; a sentence is
_HASH_OPEN = "<!-- row-sha256: "
_VISIBLE_OPEN = "**His words and the account, as filed:**\n\n"
_VISIBLE_CLOSE = "\n\n**How it was closed:** "


class RetireError(Exception):
    """A step failed or a proof was missing. Raised before anything is removed, or after a rollback."""


def pick_closed(con: sqlite3.Connection) -> list[dict]:
    """Every INTEGRATED or MISFILED row, in id order, as plain dicts of all columns."""
    cur = con.cursor()
    cur.row_factory = sqlite3.Row
    marks = ",".join("?" for _ in CLOSED_STATUSES)
    cur.execute(
        f"SELECT * FROM andrew_corrections WHERE status IN ({marks}) ORDER BY id", CLOSED_STATUSES
    )
    return [dict(r) for r in cur.fetchall()]


def unproven(rows: list[dict]) -> list[int]:
    """Ids whose close carries no proof: an INTEGRATED row with no evidence pointer, a MISFILED row with neither a
    'belongs in:' note nor an older-format dated note that says why (two real rows predate the command's wording;
    a bare 'MISFILED' is still refused). The command does not accept a close on trust."""
    bad: list[int] = []
    for r in rows:
        evidence = (r.get("integration_evidence") or "").strip()
        if r["status"] == "INTEGRATED" and not evidence:
            bad.append(r["id"])
        elif r["status"] == "MISFILED" and "belongs in:" not in evidence:
            older_note = evidence.startswith("MISFILED") and len(evidence) >= _OLDER_NOTE_MIN
            if not older_note:
                bad.append(r["id"])
    return bad


# The boundary after the extension matters: without it ".jsonl" matched as ".json" and a real file was called dead
# (Aria ran it on the live store: 91 of 117 flags were that one file).
_PATH_LIKE = re.compile(
    r"[A-Za-z0-9_./-]*/[A-Za-z0-9_.-]+\.(?:py|md|sh|jsonl|json|txt|toml|ya?ml)(?![A-Za-z0-9_])"
)


def concentrated_on(dead: dict[int, list[str]]) -> tuple[str, int] | None:
    """(file, rows) when one file carries at least half of the flagged rows (and more than two), else None.

    Aria's sanity rule: when a flag count is mostly one file, suspect the instrument and look at that file first.
    The first version of the dead-pointer check flagged 117 rows and 91 of them were one file it had mis-read."""
    counts: dict[str, int] = {}
    for paths in dead.values():
        for p in set(paths):
            counts[p] = counts.get(p, 0) + 1
    if not counts:
        return None
    top, n = max(counts.items(), key=lambda kv: kv[1])
    return (top, n) if n > 2 and n * 2 >= len(dead) else None


def tracked_files(repo_root: Path) -> list[str]:
    """The repo's real file list, so a short form of a path can be matched to the file it meant."""
    try:
        done = subprocess.run(
            ["git", "-C", str(repo_root), "ls-files"],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    return done.stdout.splitlines() if done.returncode == 0 else []


def _resolves(pointer: str, repo_root: Path, tracked: list[str]) -> bool:
    if pointer.startswith(
        "/."
    ):  # "~/.divineos/x.json" as it appears after the tilde: the data home, not the repo
        return (Path.home() / pointer.lstrip("/")).exists()
    if (repo_root / pointer).exists():
        return True
    if any(f == pointer or f.endswith("/" + pointer) for f in tracked):
        return True
    # A file that MOVED (Aria's #309): exactly one tracked file has this name under another folder. Two or more is
    # ambiguous, and an ambiguous match is not allowed to clear a pointer.
    name = pointer.rsplit("/", 1)[-1]
    return sum(1 for f in tracked if f.rsplit("/", 1)[-1] == name) == 1


def dead_pointers(
    rows: list[dict], repo_root: Path, tracked: list[str] | None = None
) -> dict[int, list[str]]:
    """Path-like evidence pointers that no longer resolve: {row id: [paths]}.

    Not a refusal (Aria: a row retired with a dead pointer is still a faithful copy): it is listed once in the dry
    run, so a close that was never really checked is visible before the rows leave. It checks that a path exists
    (as written, or as the tail of a tracked file, or in the data home), not that the file still holds the
    structure the row claims; that part is still a human read."""
    known = tracked if tracked is not None else []
    dead: dict[int, list[str]] = {}
    for r in rows:
        gone = [
            p
            for p in _PATH_LIKE.findall(r.get("integration_evidence") or "")
            if not _resolves(p, repo_root, known)
        ]
        if gone:
            dead[r["id"]] = gone
    return dead


def _row_hash(row: dict) -> str:
    return hashlib.sha256(
        json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()


def _header(seat: str, stamp: str, count: int) -> str:
    return (
        f"# Closed corrections retired from {seat}'s store, {stamp}\n\n"
        "These rows are Andrew's words and the account of each, kept whole. They are here because each one was closed "
        "(its lesson is held as structure somewhere, or it was never a failure to begin with), and a closed row does not "
        "need to sit in the live list. There is no tally here and nothing here counts against him: he gets angry, "
        "frustrated and hurt, and says things he does not mean, and he is not to be remembered for the harshest of it. "
        "Keeping his words whole is how it stays true that he is human.\n\n"
        "The live store no longer carries them. They come back with "
        "`divineos retire-corrections --restore <this file>`, which checks each row against its hash first.\n\n"
        f"{_COUNT_OPEN}{count} -->\n"
    )


def write_archive(rows: list[dict], path: Path, seat: str, stamp: str) -> None:
    """One readable block per row, each carrying its whole self as one line of JSON (what verification reads)."""
    parts = [_header(seat, stamp, len(rows))]
    for r in rows:
        payload = json.dumps(r, sort_keys=True, ensure_ascii=False)
        parts.append(
            f"\n### #{r['id']} {r['status']}\n"
            f"{_ROW_OPEN}{payload}{_ROW_CLOSE}\n"
            f"{_HASH_OPEN}{_row_hash(r)}{_ROW_CLOSE}\n\n"
            f"{_VISIBLE_OPEN}{r['correction_text']}{_VISIBLE_CLOSE}"
            f"{(r.get('integration_evidence') or '').strip()}\n"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(parts), encoding="utf-8")


def read_archive(path: Path) -> list[dict]:
    """The rows an archive file carries, read from their JSON lines. Raises RetireError if the count line and
    the rows disagree, so a file cut short cannot be mistaken for a smaller, whole one."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RetireError(f"the archive file cannot be read: {exc}") from exc
    rows: list[dict] = []
    declared = None
    awaiting_hash: dict | None = None
    for line in text.splitlines():
        if line.startswith(_COUNT_OPEN):
            declared = int(line[len(_COUNT_OPEN) :].split()[0])
        elif line.startswith(_ROW_OPEN) and line.endswith(_ROW_CLOSE):
            if awaiting_hash is not None:
                raise RetireError(f"row #{awaiting_hash.get('id')} in the archive has no hash line")
            try:
                awaiting_hash = json.loads(line[len(_ROW_OPEN) : -len(_ROW_CLOSE)])
            except ValueError as exc:
                raise RetireError(f"a row in the archive is not readable: {exc}") from exc
        elif line.startswith(_HASH_OPEN) and line.endswith(_ROW_CLOSE):
            stored = line[len(_HASH_OPEN) : -len(_ROW_CLOSE)]
            if awaiting_hash is None or _row_hash(awaiting_hash) != stored:
                shown = awaiting_hash.get("id") if awaiting_hash else "?"
                raise RetireError(
                    f"row #{shown} in the archive does not match its own hash; it was edited"
                )
            rows.append(awaiting_hash)
            awaiting_hash = None
    if awaiting_hash is not None:
        raise RetireError(f"row #{awaiting_hash.get('id')} in the archive has no hash line")
    if declared is None or declared != len(rows):
        raise RetireError(
            f"the archive declares {declared} rows but carries {len(rows)}; it is cut short or altered"
        )
    return rows


def _readable_texts(path: Path) -> dict[int, str]:
    """The text a person reads under each row heading, so verification checks the part Dad would open."""
    out: dict[int, str] = {}
    for block in path.read_text(encoding="utf-8").split("\n### #")[1:]:
        row_id = int(block.split(None, 1)[0])
        start = block.find(_VISIBLE_OPEN)
        end = block.rfind(_VISIBLE_CLOSE)
        if start == -1 or end == -1 or end < start:
            raise RetireError(f"the readable block of row #{row_id} is missing or damaged")
        out[row_id] = block[start + len(_VISIBLE_OPEN) : end]
    return out


def verify_archive(path: Path, rows: list[dict]) -> set[int]:
    """The ids PROVED present and identical. Raises unless every picked row is in the file exactly as it is
    in the store (compared by content, hashed), and the file holds nothing else."""
    in_file = {r["id"]: r for r in read_archive(path)}
    wanted = {r["id"]: r for r in rows}
    if set(in_file) != set(wanted):
        raise RetireError(
            f"the archive and the store disagree on which rows: missing {sorted(set(wanted) - set(in_file))}, "
            f"extra {sorted(set(in_file) - set(wanted))}"
        )
    readable = _readable_texts(path)
    for i, row in wanted.items():
        if _row_hash(in_file[i]) != _row_hash(row):
            raise RetireError(f"row #{i} in the archive is not identical to the row in the store")
        if readable.get(i) != row["correction_text"]:
            raise RetireError(
                f"the readable text of row #{i} differs from the row; it was edited or mangled"
            )
    return set(wanted)


def snapshot_store(db_path: Path, dest_dir: Path, stamp: str) -> Path:
    """A whole-store copy by sqlite's own backup, then opened and counted; an unreadable snapshot stops the run."""
    try:
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{db_path.stem}_before_retiring_{stamp}.db"
        n = 2
        while dest.exists():
            dest = dest_dir / f"{db_path.stem}_before_retiring_{stamp}-{n}.db"
            n += 1
        src = sqlite3.connect(db_path)
        try:
            out = sqlite3.connect(dest)
            try:
                src.backup(out)
            finally:
                out.close()
            expected = src.execute("SELECT count(*) FROM andrew_corrections").fetchone()[0]
        finally:
            src.close()
        check = sqlite3.connect(dest)
        try:
            got = check.execute("SELECT count(*) FROM andrew_corrections").fetchone()[0]
            ok = check.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            check.close()
    except (OSError, sqlite3.Error) as exc:
        raise RetireError(f"the snapshot could not be made, so nothing was removed: {exc}") from exc
    if got != expected or ok != "ok":
        raise RetireError(
            f"the snapshot is not a faithful copy ({got} rows against {expected}, check: {ok})"
        )
    return dest


def remove_rows(con: sqlite3.Connection, rows: list[dict]) -> tuple[set[int], set[int]]:
    """Delete the proved rows, each only if it is STILL exactly what the archive holds (Aria, finding 1: the
    invariant was true when the rows were picked and not when they were deleted; she reopened a row between the
    two on a copy of her store and it was deleted anyway). The transaction takes the write lock first, then
    re-reads and re-hashes every row; one that changed or is no longer closed stays in the store.

    Handed only the rows whose ids verify_archive proved. Returns (removed ids, ids left in because they changed).
    The caller commits."""
    removed: set[int] = set()
    changed: set[int] = set()
    con.execute("BEGIN IMMEDIATE")
    cur = con.cursor()
    cur.row_factory = sqlite3.Row
    for picked in rows:
        cur.execute("SELECT * FROM andrew_corrections WHERE id=?", (picked["id"],))
        now = cur.fetchone()
        if (
            now is not None
            and now["status"] in CLOSED_STATUSES
            and _row_hash(dict(now)) == _row_hash(picked)
        ):
            con.execute("DELETE FROM andrew_corrections WHERE id=?", (picked["id"],))
            removed.add(picked["id"])
        else:
            changed.add(picked["id"])
    return removed, changed


def _receipt_line(n: int, seat: str, archive: Path, snapshot: Path, stamp: str) -> str:
    return (
        f"| {stamp} | {n} closed corrections from {seat}'s store | his 2026-11-11 pruning rule: rows leave the "
        "live list when integrated or misfiled; his words kept whole, nothing counted against him | "
        f"`{archive}`; snapshot of the whole store before: `{snapshot}` | "
        f"`divineos retire-corrections --restore {archive}`; rows present and identical were verified by hash, "
        "whether each close was right was not re-judged | open |\n"
    )


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RetireError(f"the receipts file cannot be read: {exc}") from exc


def append_receipt(receipts_path: Path, line: str) -> None:
    """Add one receipt row after the last row of the table (not at the end of the file, where notes may sit)."""
    try:
        lines = receipts_path.read_text(encoding="utf-8").splitlines(keepends=True)
    except OSError as exc:
        raise RetireError(f"the receipts file cannot be read: {exc}") from exc
    last = max((i for i, ln in enumerate(lines) if ln.startswith("|")), default=None)
    if last is None:
        raise RetireError("the receipts file has no table to add a row to")
    if not lines[last].endswith("\n"):
        lines[last] += "\n"
    lines.insert(last + 1, line)
    try:
        receipts_path.write_text("".join(lines), encoding="utf-8")
    except OSError as exc:
        raise RetireError(f"the receipt could not be written: {exc}") from exc


def _archive_path(archive_dir: Path, seat: str, stamp: str) -> Path:
    path = archive_dir / f"andrew_corrections_closed_{seat}_{stamp}.md"
    n = 2
    while path.exists():  # never overwrite an archive
        path = archive_dir / f"andrew_corrections_closed_{seat}_{stamp}-{n}.md"
        n += 1
    return path


def retire(
    db_path: Path,
    *,
    seat: str,
    archive_dir: Path,
    receipts_path: Path,
    snapshot_dir: Path,
    stamp: str,
    dry_run: bool = False,
    repo_root: Path | None = None,
    skip_ids: set[int] | None = None,
) -> dict:
    """Pick, refuse the unproven, snapshot, archive, verify, then remove and receipt in one transaction.

    ``skip_ids`` keeps rows in the store that were read and do not hold as closed (the stopgap until a reopen
    command exists); an id that is not a closed row is reported, never silently ignored."""
    con = sqlite3.connect(db_path)
    try:
        picked = pick_closed(con)
        skip = set(skip_ids or ())
        closed_ids = {r["id"] for r in picked}
        skipped = sorted(skip & closed_ids)
        skip_not_closed = sorted(skip - closed_ids)
        rows = [r for r in picked if r["id"] not in skip]
        bad = unproven(rows)
        if bad:
            raise RetireError(
                f"{len(bad)} closed row(s) carry no proof of their close and nothing was moved: ids {bad}. "
                "Give each its evidence pointer or its 'belongs in' note first."
            )
        if dry_run or not rows:
            dead = (
                dead_pointers(rows, repo_root, tracked_files(repo_root))
                if repo_root is not None
                else {}
            )
            return {
                "retired": 0,
                "would_retire": len(rows),
                "archive": "",
                "snapshot": "",
                "dead_pointers": dead,
                "skipped": skipped,
                "skip_not_closed": skip_not_closed,
            }
        snapshot = snapshot_store(db_path, snapshot_dir, stamp)
        archive = _archive_path(archive_dir, seat, stamp)
        write_archive(rows, archive, seat, stamp)
        verified = verify_archive(archive, rows)
        receipts_before: str | None = None
        try:
            removed, changed = remove_rows(con, [r for r in rows if r["id"] in verified])
            if changed:
                # A row was reopened or edited after it was picked (Aria, finding 1). Leaving it in while the archive
                # holds it would make the archive and the receipt disagree, so nothing moves and the run says why.
                archive.unlink(missing_ok=True)
                raise RetireError(
                    f"rows {sorted(changed)} changed while this ran, so nothing was moved; run it again. "
                    "The snapshot of the store before is kept."
                )
            receipts_before = _read_text(receipts_path)
            append_receipt(
                receipts_path, _receipt_line(len(removed), seat, archive, snapshot, stamp)
            )
            con.commit()
        except (RetireError, sqlite3.Error) as exc:
            con.rollback()
            if (
                receipts_before is not None
            ):  # the receipt must not say a retirement happened that did not
                try:
                    receipts_path.write_text(receipts_before, encoding="utf-8")
                except OSError:
                    pass
            if isinstance(exc, sqlite3.Error):
                raise RetireError(f"the removal failed and was rolled back: {exc}") from exc
            raise
        return {
            "retired": len(removed),
            "would_retire": 0,
            "archive": str(archive),
            "snapshot": str(snapshot),
            "skipped": skipped,
            "skip_not_closed": skip_not_closed,
        }
    finally:
        con.close()


def restore(db_path: Path, archive_path: Path) -> int:
    """Put an archive's rows back into the store, original ids and all; refuses if any id is already there."""
    rows = read_archive(archive_path)
    con = sqlite3.connect(db_path)
    try:
        present = [
            r["id"]
            for r in rows
            if con.execute("SELECT 1 FROM andrew_corrections WHERE id=?", (r["id"],)).fetchone()
        ]
        if present:
            raise RetireError(f"ids {present} are already in the store; nothing was restored")
        try:
            for r in rows:
                cols = ",".join(r)
                marks = ",".join("?" for _ in r)
                con.execute(
                    f"INSERT INTO andrew_corrections ({cols}) VALUES ({marks})", list(r.values())
                )
            con.commit()
        except sqlite3.Error as exc:
            con.rollback()
            raise RetireError(f"the restore failed and was rolled back: {exc}") from exc
        return len(rows)
    finally:
        con.close()
