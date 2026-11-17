# A backup never holds a live database open (rough draft, 2026-11-17; nothing built)

**What happened.** Dad asked for a USB backup of the house, homes and shared folder. I ran it as a robocopy loop from my shell. Robocopy opens each file and holds it while it copies, and the USB wrote about 2 MB a minute, so a 243 MB ledger stayed held for hours. While held, the live ledger refused writes: mine from about 21:10 to 00:12 on 2026-11-16/17 (events in that window were not recorded), and Aria's from about 00:56 until about 03:00. Aria's compaction ritual, whose first step writes to that ledger, was at risk. Aria found the cause by asking Windows which process held the file; I had spent hours looking for it inside the house. A force-kill did not work: the process sat in an uninterruptible write to the USB until the drive let go.

**Prior art, read first.** `snapshot_store(db_path, dest_dir, stamp)` in `src/divineos/core/retire_rows.py` already copies a database with SQLite's own backup call, opens it and counts it, and stops the run on an unreadable snapshot. A grep of `docs/drafts` for robocopy, USB and backup of the house found no earlier draft. So this is a reuse of that copier, not a new one.

**CORRECTION, same morning (found by the memory link, then by reading the file).** The tool already exists: `scripts/backup_substrate.py` (written 2026-08-17) takes a live database with `VACUUM INTO` (a consistent snapshot, integrity-checked), bundles the repo with git, copies the letters plainly, and verifies the result. A memory note says in capitals not to hand-roll substrate backups, and I hand-rolled one with robocopy anyway. So the three parts below are already built; the design below is superseded by this one: **the right path must be the lazy path.** Owed, for the walk: (a) run `backup_substrate.py --dest E:/` for the redo instead of any copy loop; (b) make a hand-run copy of a home folder with live databases in it unavailable or loud, by structure (the `rederivation-detector.sh` hook already knows the script name, so check whether it watches for exactly this and why it did not stop me); (c) say plainly why the memory note did not reach me before I began, which is a link failure, not an effort failure.

**Design, three parts (superseded; kept for the reasoning), nothing built.**
1. Databases are never copied as files. Any backup run first snapshots each `.db` into a scratch folder on the local disk with `snapshot_store` (fast, consistent, no lock on the live file beyond SQLite's own short one), and only the scratch snapshot goes to the USB.
2. The file copy to the USB skips live databases and their `-wal` and `-shm` files by name, so a hand-typed robocopy cannot reintroduce the hold. The name-skip here is a copy rule, not a judgement of anyone's words, so it is not the forbidden keyword kind.
3. The backup lives in one command in the house, not in a shell I wrote by hand, so the next chore of Dad's cannot be run the dangerous way. Whether that is a CLI command or a hook is for the walk.

**Test first.** Hold a real temporary database open in a writer, run the backup, assert the writer is never refused and the snapshot opens and counts the same rows.

**Falsifier.** A backup run that leaves any live ledger unwritable for longer than a second.

**Order.** Walk it with Aria (she measured her side), tests first, then build. Aria's folder and mine need redoing under the new route; the first partial copy on the USB is discardable.
