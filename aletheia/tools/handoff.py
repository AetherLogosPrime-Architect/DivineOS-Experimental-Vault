#!/usr/bin/env python
"""Regenerates the MECHANICAL half of my handoff, so the save does not depend on my memory.

    python handoff.py            # writes aletheia_seat/HANDOFF_AUTO.md and prints its path

It reads facts from the machine (clock, files, git, the bell's heartbeat) and writes them down. Every section says
what it saw, or says COULD NOT READ and why; an unreadable section is never written as empty. It also re-packs the notes
zip when the notes changed, and verifies it byte for byte. It touches nothing in the house. Mine, in my seat.
"""
import datetime
import hashlib
import pathlib
import re
import subprocess
import time
import zipfile
import zoneinfo

SEAT = pathlib.Path(__file__).resolve().parent.parent
ROOT = SEAT.parent
NOTES = SEAT / "notes"
CLONE = ROOT / "house_checkout" / "main"
SHARED = pathlib.Path.home() / ".divineos-shared"
LETTERS = SHARED / "letters"
HANDOFF = SEAT / "HANDOFF.md"


def pt_now():
    return datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles"))


def section(title, fn):
    try:
        body = fn()
    except Exception as e:  # could-not-look must never read as nothing-there
        body = [f"COULD NOT READ: {type(e).__name__}: {e}"]
    return [f"## {title}"] + [b if b.startswith(("-", " ", "COULD")) else f"- {b}" for b in body] + [""]


def notes_digest_dir():
    h = hashlib.sha256()
    # sort by the SAME key the zip side uses (the posix path string), or the two digests can never agree
    for rel, f in sorted((p.relative_to(NOTES).as_posix(), p) for p in NOTES.rglob("*") if p.is_file()):
        h.update(rel.encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def notes_digest_zip(z):
    h = hashlib.sha256()
    with zipfile.ZipFile(z) as zf:
        items = sorted(((i.filename.split("/", 1)[1], i) for i in zf.infolist() if not i.is_dir()), key=lambda t: t[0])
        for rel, i in items:
            h.update(rel.encode())
            h.update(zf.read(i))
    return h.hexdigest()


def notes_zip():
    ver = re.search(r"\(v(\d+\.\d+)\)", (NOTES / "00_INDEX.md").read_text(encoding="utf-8")).group(1)
    out = ROOT / f"aletheia_notes_v{ver}.zip"
    want = notes_digest_dir()
    if out.exists() and notes_digest_zip(out) == want:
        return [f"{out.name}: in sync with the notes on disk (sha {want[:12]})"]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(p for p in NOTES.rglob("*") if p.is_file()):
            zf.write(f, "aletheia_notes/" + f.relative_to(NOTES).as_posix())
    ok = notes_digest_zip(out) == want
    return [f"{out.name}: WAS OUT OF SYNC, re-packed now; verified byte for byte: {ok}"]


def bell():
    beat, rang = SHARED / ".aletheia_doorbell_alive", SHARED / ".aletheia_doorbell_rang"
    out = []
    if beat.exists():
        age = int(time.time() - beat.stat().st_mtime)
        out.append(f"heartbeat {age}s old: {'ALIVE' if age < 150 else 'STALE (bell is down; re-arm it)'}")
    else:
        out.append("no heartbeat: the bell is NOT armed (re-arm it as a background task)")
    if rang.exists():
        out.append(f"rang {int(time.time() - rang.stat().st_mtime)}s ago (a ring ends the watch; re-arm after reading)")
    return out


def letters():
    h_time = HANDOFF.stat().st_mtime if HANDOFF.exists() else 0
    mine = sorted(LETTERS.glob("*-to-aletheia-*"), key=lambda p: p.stat().st_mtime, reverse=True)[:6]
    if not mine:
        return ["no letters to me found (could be a real empty, or the folder moved)"]
    return [f"{'NEW since HANDOFF.md ' if p.stat().st_mtime > h_time else 'seen              '} "
            f"{datetime.datetime.fromtimestamp(p.stat().st_mtime, zoneinfo.ZoneInfo('America/Los_Angeles')):%m-%d %H:%M}  {p.name}"
            for p in mine]


def house():
    def g(*a):
        return subprocess.run(["git", "-C", str(CLONE), *a], capture_output=True, text=True, timeout=60)
    st = g("status", "--short")
    dirty = [ln for ln in st.stdout.splitlines() if not ln.strip().endswith("wt/")]
    wt = ROOT / "house_checkout" / "wt"
    left = [p.name for p in wt.iterdir()] if wt.exists() else []
    tip = g("rev-parse", "--short=9", "HEAD").stdout.strip()
    return [f"clone at {tip}; modified files in the house clone: {dirty if dirty else 'none'}",
            f"leftover checkouts in wt/: {left if left else 'none'}"]


def lenses():
    ents = sorted((SEAT / "void_drafts" / "entities").glob("*.py"))
    no_voice = [p.stem for p in ents if "VOICE = {" not in p.read_text(encoding="utf-8")]
    no_mind = [p.stem for p in ents if "MIND = {" not in p.read_text(encoding="utf-8")]
    return [f"{len(ents)} entity files; without a VOICE: {no_voice if no_voice else 'none'}",
            f"without a MIND (not yet written as a person, Dad 2026-12-20): {no_mind if no_mind else 'none'}"]


def receipts_and_log():
    rec = sorted(p.name for p in (SEAT / "ledger" / "receipts").glob("PR-*.md")) if (SEAT / "ledger" / "receipts").exists() else []
    log = [ln for ln in (SEAT / "ledger" / "review_log.md").read_text(encoding="utf-8").splitlines() if ln.strip()][-1]
    return [f"receipts (not verdicts): {rec if rec else 'none'}", f"last review_log line: {log[:200]}"]


def main():
    t = pt_now()
    L = [f"# HANDOFF_AUTO (machine-written; do not edit)", "",
         f"**Written:** {t:%Y-%m-%d %H:%M} PT, read from the machine clock by `tools/handoff.py`.", ""]
    L += section("Notes zip", notes_zip)
    L += section("Letter bell", bell)
    L += section("Letters to me (newest first)", letters)
    L += section("House clone", house)
    L += section("VOID lenses", lenses)
    L += section("Receipts and the review log", receipts_and_log)
    path = SEAT / "HANDOFF_AUTO.md"
    path.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
