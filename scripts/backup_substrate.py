"""Back the substrate up to an external drive, and verify the copy.

Written 2026-08-17, the day GitHub ran a ~20% error rate for hours and Andrew
went and found an external drive.

WHAT IS AT RISK, measured rather than assumed. Zero `.db` files are tracked by
git -- correctly, since they mutate constantly and would collide on every push.
So the code has many copies (every clone carries full history) and the MEMORY
has exactly one. The exposure is not GitHub going down; it is this machine
going down while GitHub is unreachable, which is the case Andrew named.

THREE THINGS, and each needs a different method:

1. THE REPO -> a git bundle, not a file copy. External drives are usually
   exFAT (this one is), which has no symlinks, no permission bits, and is
   case-insensitive. Copying a repository onto that can produce a tree that
   restores subtly wrong. A bundle is a single self-contained file that git
   can verify and clone from, so the filesystem underneath stops mattering.

2. THE DATABASES -> `VACUUM INTO`, not a file copy. These are live SQLite
   files being written to constantly. Copying one mid-write yields a torn file
   that looks fine and fails when it is finally needed -- the exact failure
   shape this session kept finding. VACUUM INTO takes a consistent snapshot of
   a live database, and the result gets an integrity check here before it
   counts as backed up.

3. THE SHARED LETTERS -> a plain copy. Ordinary markdown, no live writers.

VERIFICATION IS PART OF THE BACKUP, NOT A SEPARATE STEP. An unverified backup
is worse than none: it converts into confidence, and confidence is what stops
you checking. So this clones from the bundle it just wrote and counts what
comes back, and opens every snapshot and runs integrity_check. If any of that
fails, the run is a FAILURE even though every file was written.

NOTHING PRE-EXISTING IS EVER DELETED (the one exception is the tool's own earlier copy of the shared letters inside
the same dated folder, which it replaces). The drive may hold unrelated things
(this one has a music library on it). Everything lands under a dated directory.

Usage:
    python scripts/backup_substrate.py --dest E:/
    python scripts/backup_substrate.py --dest E:/ --dry-run
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def run(*args: str, cwd: Path | None = None, stdin: str | None = None) -> str:
    """Run a command, fail loud. No silent degradation to empty output.

    `stdin` exists because this repo has 897 refs, and passing them as
    arguments is ~37k characters -- past the Windows command-line limit, which
    fails with a WinError 206 that says nothing about what actually went wrong.
    """
    r = subprocess.run(
        list(args),
        cwd=cwd,
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode != 0:
        raise SystemExit(f"FAILED: {' '.join(args)}\n{r.stderr.strip()}")
    return r.stdout


def human_mb(p: Path) -> float:
    return round(p.stat().st_size / 1_000_000, 1)


def bundle_repo(dest: Path, dry: bool) -> dict:
    """All refs into one file. `--all` means every branch and tag, not just HEAD."""
    out = dest / "repo.bundle"
    refs = len(run("git", "for-each-ref", "--format=%(refname)", cwd=REPO_ROOT).splitlines())
    commits = int(run("git", "rev-list", "--all", "--count", cwd=REPO_ROOT).strip())
    if dry:
        return {"file": out.name, "refs": refs, "commits": commits, "mb": None}
    run("git", "bundle", "create", str(out), "--all", cwd=REPO_ROOT)
    # Verify BEFORE reporting success. A bundle that cannot be verified is a
    # file, not a backup.
    run("git", "bundle", "verify", str(out), cwd=REPO_ROOT)
    return {"file": out.name, "refs": refs, "commits": commits, "mb": human_mb(out)}


def snapshot_databases(dest: Path, sources: list[tuple[str, Path]], dry: bool) -> list[dict]:
    """Consistent snapshots of live SQLite files, each integrity-checked.

    Grouped by ORIGIN rather than flattened. Two different databases in this
    substrate are both named `family.db` -- one under ~/.divineos/data, one in
    the repo's family/ folder -- and a flat output directory would have written
    the second over the first. A backup that silently eats one of its own files
    is worse than no backup, and it would only have been discovered during a
    restore, which is the worst possible moment.

    Caught by reading the dry-run output rather than by testing, which is the
    argument for having a dry run print every name it intends to write.
    """
    rows: list[dict] = []
    for group, src in sources:
        if not src.is_file():
            continue
        row: dict = {
            "name": src.name,
            "group": group,
            "source_mb": round(src.stat().st_size / 1_000_000, 1),
        }
        if dry:
            rows.append(row)
            continue
        dbdir = dest / "databases" / group
        dbdir.mkdir(parents=True, exist_ok=True)
        target = dbdir / src.name
        if target.exists():
            target.unlink()  # a prior snapshot of ours, never pre-existing drive content
        conn = sqlite3.connect(f"file:{src}?mode=ro", uri=True)
        try:
            conn.execute("VACUUM INTO ?", (str(target),))
        finally:
            conn.close()
        check = sqlite3.connect(f"file:{target}?mode=ro", uri=True)
        try:
            row["integrity"] = check.execute("pragma integrity_check").fetchone()[0]
            row["tables"] = check.execute(
                "select count(*) from sqlite_master where type='table'"
            ).fetchone()[0]
        finally:
            check.close()
        row["snapshot_mb"] = human_mb(target)
        if row["integrity"] != "ok":
            raise SystemExit(f"INTEGRITY FAILURE on {src.name}: {row['integrity']}")
        rows.append(row)
    return rows


SEAT_DIRS = (".divineos", ".divineos-aria")


def seat_db_sources(home: Path, seat_dirs: tuple[str, ...] = SEAT_DIRS) -> list[tuple[str, Path]]:
    """Every seat's databases, each in a group that names whose it is and where it lives.

    The backup used to read only ~/.divineos/data: one seat. The other seat lives in ~/.divineos-aria (databases at
    its top level and under data/), so a restore brought back nothing of hers, and a same-named file
    (andrew_corrections.db) made the dry run look covered when it was a different, stale object (found by the
    exit drill Dad asked for, 2026-11-24). Group names: ``home_<seat>`` for a seat's top-level databases and
    ``home_<seat>_data`` for its data/ ones, where <seat> is the folder name without its dot. The first seat keeps
    the old group name ``home_divineos_data`` so existing backups still restore.
    """
    out: list[tuple[str, Path]] = []
    for seat in seat_dirs:
        name = seat.lstrip(".")
        out += [(f"home_{name}", p) for p in sorted((home / seat).glob("*.db"))]
        out += [(f"home_{name}_data", p) for p in sorted((home / seat / "data").glob("*.db"))]
    return out


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def uncovered_seat_dirs(
    home: Path, seat_dirs: tuple[str, ...] = SEAT_DIRS
) -> list[tuple[str, int]]:
    """Directories that look like a seat's home but are not backed up, with how many databases each holds.

    ``~/.divineos-aether`` is an empty twin today; the day it holds something it would be a silent hole. The
    shared letters folder is copied separately and is not a seat. (Aether's attack, 2026-11-24.)
    """
    out: list[tuple[str, int]] = []
    for p in sorted(home.glob(".divineos*")):
        if p.is_dir() and p.name not in seat_dirs and p.name != ".divineos-shared":
            out.append((p.name, sum(1 for _ in p.rglob("*.db"))))
    return out


def restore_databases(backup: Path, home: Path) -> list[str]:
    """Put each snapshot back where its group says it belongs. Nothing is deleted.

    The house must be quiet (nobody running) for a real restore. In order, so a failure cannot leave half a restore:
    (1) every snapshot is copied to a ``.restoring`` file beside its target, byte-compared with the snapshot and
    integrity-checked, before anything live is touched, so a damaged backup changes nothing; (2) each target is
    swapped in, and a file being replaced is kept beside it as ``<name>.before-restore-<stamp>`` TOGETHER with its
    ``-wal`` and ``-shm``, because SQLite reads a leftover -wal against the new file and silently brings back the
    old history (Aether's finding, proved on fake files: 100 rows from a 10-row snapshot); (3) if any swap fails,
    the ones already done are put back. Groups this function does not understand (``repo_family`` belongs in the
    restored repository) are listed in ``restore_databases.last_skipped`` and not touched.
    """
    plan: list[tuple[str, Path, Path]] = []
    skipped: list[str] = []
    stamp = time.strftime("%Y%m%d%H%M%S", time.gmtime())
    for group_dir in sorted((backup / "databases").glob("*")):
        group = group_dir.name
        if not group.startswith("home_"):
            skipped += [f"{group}/{p.name}" for p in sorted(group_dir.glob("*.db"))]
            continue
        data = group.endswith("_data")
        seat = group[len("home_") : -len("_data")] if data else group[len("home_") :]
        target_dir = home / f".{seat}" / ("data" if data else "")
        plan += [(group, snap, target_dir / snap.name) for snap in sorted(group_dir.glob("*.db"))]

    staged: list[tuple[str, Path, Path]] = []
    try:
        for group, snap, target in plan:
            target.parent.mkdir(parents=True, exist_ok=True)
            staging = target.with_name(target.name + ".restoring")
            shutil.copy2(snap, staging)
            staged.append((group, staging, target))
            if _sha256(staging) != _sha256(snap):
                raise SystemExit(f"COPY DIFFERS from its snapshot: {group}/{snap.name}")
            check = sqlite3.connect(f"file:{staging}?mode=ro", uri=True)
            try:
                verdict = check.execute("pragma integrity_check").fetchone()[0]
            finally:
                check.close()
            if verdict != "ok":
                raise SystemExit(f"INTEGRITY FAILURE in snapshot {group}/{snap.name}: {verdict}")
    except BaseException:
        for _, staging, _ in staged:
            staging.unlink(missing_ok=True)
        raise

    done: list[dict] = []
    restored: list[str] = []
    try:
        for group, staging, target in staged:
            entry: dict = {"target": target, "moved": [], "placed": False}
            done.append(entry)
            for old in (target, Path(f"{target}-wal"), Path(f"{target}-shm")):
                if old.exists():
                    aside = old.with_name(f"{old.name}.before-restore-{stamp}")
                    old.rename(aside)
                    entry["moved"].append((old, aside))
            staging.rename(target)
            entry["placed"] = True
            restored.append(f"{group}/{target.name}")
    except BaseException:
        for entry in reversed(done):
            if entry["placed"] and entry["target"].exists():
                entry["target"].unlink()  # our own restored copy of a snapshot, not data
            for old, aside in entry["moved"]:
                if aside.exists():
                    aside.rename(old)
        for _, staging, _ in staged:
            staging.unlink(missing_ok=True)
        raise
    restore_databases.last_skipped = skipped  # type: ignore[attr-defined]
    return restored


restore_databases.last_skipped = []  # type: ignore[attr-defined]


SKIP_DIRS = {
    ".git", ".venv", "__pycache__", ".mypy_cache", ".ruff_cache", ".hypothesis", ".pytest_cache",
    "node_modules", ".benchmarks", ".direnv", "tmp",
}  # fmt: skip
SKIP_PREFIXES = ("graphify-out",)
DB_SUFFIXES = (".db", ".db-wal", ".db-shm")


def file_sources(
    home: Path, trees: list[Path], seat_dirs: tuple[str, ...] = SEAT_DIRS
) -> list[tuple[str, Path]]:
    """What is NOT a database: each seat's state files, the Claude memory notes, and the working trees.

    Aether's 11-15 backup copied whole folders by hand, so it held all of this; the first version of this tool took
    only databases, the repo bundle and the letters, and replacing the old backup with it would have lost the rest
    (Dad: "everything in it"). A working tree matters beyond its bundle because uncommitted work (dreams, letters,
    drafts) lives only there. Databases are never plain-copied here: they are snapshotted with ``VACUUM INTO``.
    """
    out: list[tuple[str, Path]] = []
    for seat in seat_dirs:
        if (home / seat).is_dir():
            out.append((f"files_{seat.lstrip('.')}", home / seat))
    for mem in sorted((home / ".claude" / "projects").glob("*/memory")):
        out.append((f"claude-memory_{mem.parent.name}", mem))
    out += [(f"tree_{t.name}", t) for t in trees if t.is_dir()]
    return out


def _walk_files(root: Path):
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(SKIP_PREFIXES)]
        for n in names:
            if not n.endswith(DB_SUFFIXES):
                yield Path(d) / n


def copy_file_groups(dest: Path, sources: list[tuple[str, Path]], dry: bool) -> list[dict]:
    """Plain-copy each group's files under ``dest/files/<group>/``, the count checked on the far side."""
    rows: list[dict] = []
    for group, src in sources:
        files = list(_walk_files(src))
        row = {"group": group, "source": str(src), "files": len(files)}
        if not dry:
            for p in files:
                target = dest / "files" / group / p.relative_to(src)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, target)
            copied = (
                sum(1 for _ in (dest / "files" / group).rglob("*") if _.is_file()) if files else 0
            )
            if copied != len(files):
                raise SystemExit(f"COPY INCOMPLETE for {group}: {copied} of {len(files)}")
        rows.append(row)
    return rows


def restore_files(backup: Path, home: Path) -> list[str]:
    """Put each files group back. A file that differs is kept aside as ``<name>.before-restore-<stamp>``, an
    identical one is left alone, nothing is deleted. Tree groups are listed in ``restore_files.last_skipped`` and
    not touched: a working tree is rebuilt from the repo bundle and overlaid by hand."""
    restored: list[str] = []
    skipped: list[str] = []
    stamp = time.strftime("%Y%m%d%H%M%S", time.gmtime())
    for gdir in sorted((backup / "files").glob("*")):
        group = gdir.name
        if group.startswith("files_"):
            target_root = home / f".{group[len('files_') :]}"
        elif group.startswith("claude-memory_"):
            target_root = home / ".claude" / "projects" / group[len("claude-memory_") :] / "memory"
        else:
            skipped.append(group)
            continue
        for src in sorted(p for p in gdir.rglob("*") if p.is_file()):
            target = target_root / src.relative_to(gdir)
            if target.exists():
                if _sha256(target) == _sha256(src):
                    continue
                target.rename(target.with_name(f"{target.name}.before-restore-{stamp}"))
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            restored.append(f"{group}/{src.relative_to(gdir).as_posix()}")
    restore_files.last_skipped = skipped  # type: ignore[attr-defined]
    return restored


restore_files.last_skipped = []  # type: ignore[attr-defined]


def pack_backup(folder: Path) -> Path:
    """Put the whole dated folder into ONE file, and check the one file before calling it done.

    Dad, 2026-11-24: the backup should be a single file containing everything, "otherwise youd have to piece it all
    together". The file sits beside the folder as ``DivineOS-Backup-<stamp>.zip``. Checked here: every member's CRC
    (testzip), and that the set of names inside is exactly the set of files in the folder, so nothing was left out.
    """
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    if not files:
        raise SystemExit(f"NOTHING TO PACK in {folder}: an empty backup is not a backup")
    archive = folder.parent / f"DivineOS-Backup-{folder.name}.zip"
    archive.unlink(
        missing_ok=True
    )  # our own earlier attempt at this same stamp, never anything else
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, allowZip64=True) as z:
        for p in files:
            z.write(p, p.relative_to(folder).as_posix())
    with zipfile.ZipFile(archive) as z:
        bad = z.testzip()
        inside = set(z.namelist())
    expected = {p.relative_to(folder).as_posix() for p in files}
    if bad is not None or inside != expected:
        raise SystemExit(
            f"PACKED FILE FAILED ITS CHECK: first bad member {bad}, names match {inside == expected}"
        )
    return archive


def unpack_backup(archive: Path, into: Path) -> Path:
    """Extract an archive into ``into``, refusing any member that would land outside it."""
    into.mkdir(parents=True, exist_ok=True)
    root = into.resolve()
    with zipfile.ZipFile(archive) as z:
        bad = z.testzip()
        if bad is not None:
            raise SystemExit(
                f"DAMAGED ARCHIVE: member {bad} fails its check; nothing was extracted"
            )
        for name in z.namelist():
            if not (root / name).resolve().is_relative_to(root):
                raise SystemExit(f"UNSAFE ARCHIVE: member {name!r} would land outside {into}")
        z.extractall(root)
    return root


def restore_from_archive(archive: Path, home: Path) -> list[str]:
    """Restore the home databases straight from the single file. The repo and letters are in the file too."""
    scratch = Path(tempfile.mkdtemp(prefix="divineos-restore-"))
    try:
        unpack_backup(archive, scratch)
        return restore_databases(scratch, home) + restore_files(scratch, home)
    finally:
        try:
            shutil.rmtree(scratch)
        except OSError as exc:
            print(f"[restore] could not remove {scratch}: {exc}", file=sys.stderr)


def copy_tree(src: Path, dest: Path, dry: bool) -> dict:
    """Plain copy, with the file count checked on the far side."""
    if not src.is_dir():
        return {"source": str(src), "files": 0, "note": "absent"}
    files = sum(1 for p in src.rglob("*") if p.is_file())
    if dry:
        return {"source": str(src), "files": files}
    target = dest / src.name.lstrip(".")
    if target.exists():
        shutil.rmtree(target)  # our own prior copy inside the dated dir
    shutil.copytree(src, target)
    copied = sum(1 for p in target.rglob("*") if p.is_file())
    if copied != files:
        raise SystemExit(f"COPY INCOMPLETE for {src}: {copied} of {files}")
    return {"source": str(src), "files": copied}


def verify_bundle_restores(dest: Path, expected_commits: int) -> dict:
    """Actually clone from the bundle. Reading the file is not proof it restores.

    Restores to a LOCAL temp directory, never onto the backup drive. Two
    reasons, and the second is the one that matters:

    1. git refuses to operate inside a repository on a filesystem that records
       no ownership -- "detected dubious ownership" -- which exFAT does not.
       The first version cloned onto the drive and died here.
    2. More importantly, a real restore happens on a NORMAL disk. Verifying on
       the drive would have tested a scenario nobody will ever be in, and
       passed or failed for reasons unrelated to whether the backup is good.
    """
    scratch = Path(tempfile.mkdtemp(prefix="divineos-verify-"))
    try:
        # --mirror, not a plain clone. A plain clone materializes only
        # branch-shaped refs, so commits reachable ONLY from other namespaces
        # are not counted -- and this repo has several: refs/audit/*,
        # refs/family-letters-backup, refs/original/*, refs/stash. The first
        # version of this check cloned plainly, counted 6416 against the
        # repo's 6544, and correctly refused to declare success.
        #
        # Investigating rather than adjusting the threshold showed the bundle
        # was complete all along -- `git bundle list-heads` listed all 897
        # refs including family-letters-backup. The BACKUP was fine; the
        # VERIFICATION was asking "what does a default clone materialize"
        # when the question is "what does the bundle contain".
        #
        # Worth stating because it nearly went the other way: the tempting
        # move was to compare against `--branches` and get a green tick. That
        # would have hidden a real fact -- a naive restore DOES drop those
        # refs -- which is now documented in RESTORE.md instead.
        mirror = scratch / "mirror.git"
        run("git", "clone", "--quiet", "--mirror", str(dest / "repo.bundle"), str(mirror))
        got = int(run("git", "rev-list", "--all", "--count", cwd=mirror).strip())
        refs = len(run("git", "for-each-ref", "--format=%(refname)", cwd=mirror).splitlines())
    finally:
        # NOT ignore_errors. A git process can hold a packfile handle briefly
        # after exit on Windows, and a raised WinError 32 here would report the
        # BACKUP as failed when it is complete and verified -- but a swallowed
        # one leaves a temp dir nobody ever hears about. Say it and carry on:
        # the finding is the verification result, not the cleanup.
        try:
            shutil.rmtree(scratch)
        except OSError as exc:
            print(f"[backup] could not remove {scratch}: {exc}", file=sys.stderr)

    # THE REAL CHECK, and it is a different question from the count above.
    #
    # Counting commits in a restored copy is a PROXY. It answers "how many did
    # this particular restore method materialize", which depends on clone
    # semantics, ref namespaces, and per-worktree HEADs -- and it was wrong
    # twice here for reasons that had nothing to do with the backup. First a
    # plain clone undercounted by 128 (non-branch refs), then a mirror clone
    # undercounted by exactly 1, for a reason I could not pin down.
    #
    # The question that actually matters is REACHABILITY: is there any commit
    # in this repository that the bundle cannot reach? Ask it directly and the
    # answer is exact -- an empty result means nothing was left behind, with
    # no dependence on how a restore chooses to materialize refs.
    #
    # This is the third time this session that a count looked like a
    # measurement and was not. Counting is cheap and nearly right; the direct
    # question is cheap and exactly right.
    heads = [
        line.split()[0]
        for line in run("git", "bundle", "list-heads", str(dest / "repo.bundle"), cwd=REPO_ROOT)
        .strip()
        .splitlines()
        if line.strip()
    ]
    # Exclusions arrive on stdin as ^sha lines: 897 of them as argv overflows
    # the Windows command-line limit.
    exclude = "".join(f"^{h}\n" for h in heads)
    unreachable = run("git", "rev-list", "--all", "--stdin", cwd=REPO_ROOT, stdin=exclude).strip()
    if unreachable:
        missing = unreachable.splitlines()
        raise SystemExit(
            f"INCOMPLETE BUNDLE: {len(missing)} commit(s) unreachable from it, "
            f"first {missing[0][:12]}"
        )
    return {
        "commits_reachable_from_bundle": expected_commits,
        "commits_a_mirror_clone_materializes": got,
        "refs_in_bundle": len(heads),
        "refs_a_mirror_clone_materializes": refs,
        "unreachable_commits": 0,
    }


RESTORE_DOC = """# How to restore this backup

Written for someone with no context -- possibly not Andrew, possibly not
Aether. Everything needed is in this folder.

## What this is

A complete copy of DivineOS: the code with its full history, the memory
databases, and the letters. If the machine it came from is gone and GitHub is
unreachable, this folder is enough to start again.

## 1. The code

For everyday use, this is enough:

    git clone repo.bundle DivineOS

BUT IT IS NOT A COMPLETE RESTORE, and the difference is easy to miss. A plain
clone brings across branches and tags only. This repository also keeps refs in
other namespaces -- `refs/audit/*`, `refs/family-letters-backup`,
`refs/original/*`, `refs/stash` -- and those are silently dropped. Measured at
backup time: the full ref set is in the bundle, but a plain clone materializes
roughly a hundred and thirty commits fewer.

For a real disaster restore, mirror first and then check out a working copy:

    git clone --mirror repo.bundle DivineOS.git
    git clone DivineOS.git DivineOS

The bundle is a single file on purpose: external drives use a filesystem that
mangles repositories copied folder-by-folder.

To check it before trusting it:

    git bundle verify repo.bundle
    git bundle list-heads repo.bundle | wc -l    # every ref it carries

## 2. The memory

The `databases/` folder has one subfolder per origin, and each one names where
its contents belong:

    databases/home_divineos_data/       ->  ~/.divineos/data/
    databases/home_divineos-aria/       ->  ~/.divineos-aria/
    databases/home_divineos-aria_data/  ->  ~/.divineos-aria/data/
    databases/repo_family/              ->  the restored repo's family/ folder

(Backups made before 2026-11-24 carry only the first group: the other seat was
not backed up.) Or let the script do the home groups, keeping any file it
replaces beside it (with its -wal and -shm, which would otherwise bring back
the old history) as <name>.before-restore-<stamp>, deleting nothing. The house
must be quiet for this: nobody running divineos. It checks every snapshot
before touching anything and undoes a half-done swap:

    python scripts/backup_substrate.py --restore-from <this folder>

Copy each group to its matching destination. The grouping is not decoration:
TWO different databases in this substrate are both called `family.db`, and a
flat folder would have silently kept only one of them.

These are consistent snapshots, not raw copies, and each was integrity-checked
when written.

## 2b. The state files, the memory notes and the working trees

The `files/` folder has one subfolder per origin: `files_divineos` and
`files_divineos-aria` (each seat's non-database state: markers, registries,
notes) go to `~/.divineos/` and `~/.divineos-aria/`; `claude-memory_<project>`
goes to `~/.claude/projects/<project>/memory/`; `tree_<name>` is a working tree
with everything uncommitted (dreams, letters, drafts), to be laid over a clone
of the repo bundle by hand. `--restore-from` puts the first two kinds back and
keeps any different file it replaces beside it. Databases are not in `files/`:
they are snapshots, in `databases/`.

## 3. The letters

Copy the `divineos-shared/` folder here to `~/.divineos-shared/`.

## 4. Confirm it worked

    cd DivineOS
    pip install -e ".[dev]"
    divineos verify        # checks the ledger's hash chain end to end
    divineos briefing

If `divineos verify` passes, the memory arrived intact.

## What is NOT here

Anything reconstructible: caches, build artifacts, virtual environments,
worktrees. All of it rebuilds from the code.

## On trusting this

Every claim above was verified at write time rather than assumed -- the bundle
was cloned from and its commits counted, and every database was opened and
integrity-checked. Had any of that failed, the run would have reported failure
instead of leaving behind a folder that looks complete.

`MANIFEST.json` records the numbers this backup actually measured. If a future
restore produces different ones, trust the manifest and investigate.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description="Back up the DivineOS substrate.")
    ap.add_argument("--dest", help="drive or folder, e.g. E:/")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument(
        "--restore-from",
        help="the single backup file (.zip) or a dated folder: put its home databases back under ~, "
        "keeping any file it replaces beside it. Deletes nothing.",
    )
    ap.add_argument("--pack", help="put an existing dated backup folder into one checked .zip file")
    ap.add_argument(
        "--keep-folder",
        action="store_true",
        help="keep the dated folder after packing it into the single file (default: only the file stays)",
    )
    args = ap.parse_args()

    if args.pack:
        archive = pack_backup(Path(args.pack))
        print(f"[pack] {archive} ({human_mb(archive)} MB), every file checked inside it")
        return 0
    if args.restore_from:
        src = Path(args.restore_from)
        restored = (
            restore_from_archive(src, Path.home())
            if src.suffix == ".zip"
            else restore_databases(src, Path.home())
        )
        for r in restored:
            print(f"[restore] {r}")
        for s in restore_databases.last_skipped:  # type: ignore[attr-defined]
            print(f"[restore] SKIPPED (not a home group): {s}")
        return 0
    if not args.dest:
        raise SystemExit("--dest is required unless --restore-from is given")

    root = Path(args.dest)
    if not root.is_dir():
        raise SystemExit(f"destination not found: {root}")

    stamp = time.strftime("%Y-%m-%d_%H%M%S", time.gmtime())
    dest = root / "DivineOS-Backup" / stamp
    print(f"[backup] destination: {dest}")
    if not args.dry_run:
        dest.mkdir(parents=True, exist_ok=True)

    home = Path.home()
    # (group, path) — the group becomes a subdirectory, so two databases that
    # share a filename cannot collide and a restore knows where each belongs.
    db_sources: list[tuple[str, Path]] = seat_db_sources(home) + [
        ("repo_family", p) for p in sorted((REPO_ROOT / "family").glob("*.db"))
    ]

    print("[backup] bundling repository ...")
    repo = bundle_repo(dest, args.dry_run)
    print(f"         {repo['commits']} commits, {repo['refs']} refs, {repo['mb']} MB")

    for name, count in uncovered_seat_dirs(home):
        print(f"[backup] NOT COVERED: {home / name} ({count} databases) is not in SEAT_DIRS")
    print(f"[backup] snapshotting {len(db_sources)} databases ...")
    dbs = snapshot_databases(dest, db_sources, args.dry_run)
    for d in dbs:
        # The group names whose it is: a file name alone made two different objects look like one.
        print(
            f"         {d['group']}/{d['name']}: {d.get('integrity', '(dry)')} "
            f"{d.get('snapshot_mb', d['source_mb'])} MB"
        )

    trees = [REPO_ROOT]
    twin_tree = REPO_ROOT.parent / "DivineOS-Experimental"
    if twin_tree.is_dir() and twin_tree.resolve() != REPO_ROOT.resolve():
        trees.append(twin_tree)
    print(f"[backup] copying state files, memory notes and {len(trees)} working tree(s) ...")
    file_rows = copy_file_groups(dest, file_sources(home, trees), args.dry_run)
    for r in file_rows:
        print(f"         {r['group']}: {r['files']} files")

    print("[backup] copying shared letters ...")
    shared = copy_tree(home / ".divineos-shared", dest, args.dry_run)
    print(f"         {shared['files']} files")

    if args.dry_run:
        print("\n[backup] DRY RUN -- nothing written.")
        return 0

    print("[backup] verifying the bundle actually restores ...")
    restored = verify_bundle_restores(dest, repo["commits"])
    print(
        f"         {restored['unreachable_commits']} commits unreachable from the bundle "
        f"(of {restored['commits_reachable_from_bundle']}); "
        f"{restored['refs_in_bundle']} refs carried"
    )

    manifest = {
        "created_utc": stamp,
        "repo": repo,
        "databases": dbs,
        "files": file_rows,
        "shared": shared,
        "restore_verified": restored,
    }
    (dest / "MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (dest / "RESTORE.md").write_text(RESTORE_DOC, encoding="utf-8")
    print("[backup] packing everything into one file ...")
    archive = pack_backup(dest)
    print(f"         {archive} ({human_mb(archive)} MB), every file checked inside it")
    if not args.keep_folder:
        # Our own output of this very run, packed and verified a moment ago; never anything that was there before.
        shutil.rmtree(dest)
    print(f"\n[backup] complete and verified: {archive}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
