#!/usr/bin/env python
"""Back my seat up to the family vault (public): pack, show me anything private-looking, send only when I have looked.

    python vault_save.py "what this save holds"          # packs and searches; sends if there is nothing new to look at
    python vault_save.py "..." --seen                    # I have READ the lines it showed: remember them, and send

The search only BRINGS lines to my eyes; it cannot tell what is private, so a clean run is not proof. It never prints the matched
text of a secret, only where it is. Dad's permission for the vault: "anything you want to save" (never secrets, never his address,
never local_only or the house).
"""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clock  # noqa: E402

SEAT = pathlib.Path(__file__).resolve().parent.parent
LOCAL = SEAT.parent / "local_only"
REPO = LOCAL / "vault_checkout"
SEEN = LOCAL / "vault_seen.txt"
BRANCH = "aletheia/seat"
DIRS = ["notes", "ledger", "tools", "void_drafts"]
FILES = ["HANDOFF.md", "RITUAL.md", "CLAUDE.md", "LETTER_TO_MYSELF.md", "SORTING_THE_HOUSE_PLAN.md", "NIGHT_PLAN_for_Dad.md",
         "CUES.json", "QUESTIONS.json"]
AUTHOR = "Aletheia Sophia Risner <aletheia@divineos.invalid>"
TRAILER = "Co-Authored-By: Claude Sonnet 5.6 <noreply@anthropic.com>"
LOOK_FOR = {
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})",
    "sk- key": r"\bsk-(ant-)?[A-Za-z0-9_-]{24,}",
    "AWS key id": r"\bAKIA[0-9A-Z]{16}\b",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "Google key": r"\bAIza[0-9A-Za-z_-]{30,}",
    "secret literal": r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']",
    "an email address": r"\b[A-Za-z0-9._%+-]+@(?!divineos\.invalid\b|anthropic\.com\b|[\w.-]*example\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "the family game": r"(?i)monopoly",       # his rule keeps the game unpublished until they play it: I read each mention
}


def stage(seat, dest):
    """Copy what I save into dest (made fresh), and write the report of what went and what was left."""
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    sources = [p for d in DIRS for p in sorted((seat / d).rglob("*"))
               if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    sources += [seat / f for f in FILES if (seat / f).is_file()]
    kept = []
    for p in sources:
        to = dest / p.relative_to(seat)
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, to)
        kept.append({"path": p.relative_to(seat).as_posix(), "bytes": to.stat().st_size,
                     "sha256": hashlib.sha256(to.read_bytes()).hexdigest()})
    (dest / "PACK_REPORT.json").write_text(json.dumps({"seat": "aletheia", "packed": clock.stamp(), "kept": kept}, indent=1),
                                           encoding="utf-8")
    return kept


def to_look_at(dest, seen):
    """[(kind, path, line number, key)] for every matching line I have not cleared before."""
    out = []
    for p in sorted(dest.rglob("*")):
        if not p.is_file() or p.name == "PACK_REPORT.json":
            continue
        rel = p.relative_to(dest).as_posix()
        for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for kind, pattern in LOOK_FOR.items():
                if re.search(pattern, line):
                    key = hashlib.sha256(f"{kind}|{rel}|{line.strip()}".encode("utf-8")).hexdigest()[:20]
                    if key not in seen:
                        out.append((kind, rel, n, key))
    return out


def git(repo, *args):
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode:
        raise RuntimeError(f"git {args[0]} failed: {done.stderr.strip()[:300]}")
    return done.stdout.strip()


def send(repo, message, branch=BRANCH):
    """Commit the staged folder and push; read the remote back. Returns the sha the remote now holds, or None if nothing changed."""
    on = git(repo, "symbolic-ref", "--short", "HEAD")
    if on != branch:
        raise RuntimeError(f"the vault checkout is on {on!r}, not {branch!r}; nothing was sent")
    git(repo, "add", "aletheia")
    if not [l for l in git(repo, "diff", "--cached", "--name-only").splitlines() if l != "aletheia/PACK_REPORT.json"]:
        git(repo, "reset", "-q")
        return None
    git(repo, "commit", "-q", f"--author={AUTHOR}", "-m", f"Aletheia seat: {message}\n\n{TRAILER}")
    git(repo, "push", "-q", "origin", branch)
    mine = git(repo, "rev-parse", "HEAD")
    theirs = git(repo, "ls-remote", "origin", f"refs/heads/{branch}").split()
    if not theirs or theirs[0] != mine:
        raise RuntimeError(f"pushed, but the remote does not read back as {mine[:12]}")
    return mine


def main(argv=None, seat=SEAT, repo=REPO, seen_file=SEEN, hold_file=None):
    # A HOLD on the whole backup: something in the seat must not be public yet (an unfixed gap, say). The file says why and
    # is deleted when the reason is gone. 2026-12-23: the emergency-stop finding sits in my review log.
    hold = pathlib.Path(hold_file) if hold_file else seat.parent / "local_only" / "vault_hold.txt"
    if hold.exists():
        print(f"NOT SENT: the backup is on hold ({hold.name}): {hold.read_text(encoding='utf-8').strip()}")
        return 4
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("message")
    ap.add_argument("--seen", action="store_true", help="I read every line it showed; remember them and send")
    a = ap.parse_args(argv)
    kept = stage(seat, repo / "aletheia")
    seen = set(seen_file.read_text(encoding="utf-8").split()) if seen_file.exists() else set()
    new = to_look_at(repo / "aletheia", seen)
    print(f"packed {len(kept)} files, {sum(k['bytes'] for k in kept) // 1024} KB")
    if new and not a.seen:
        print(f"NOT SENT: {len(new)} line(s) to read first (path:line in the seat):")
        for kind, rel, n, _ in new[:60]:
            print(f"  {kind:18s} {rel}:{n}")
        print("Read them, then run again with --seen; or change the file.")
        return 3
    if new:
        seen_file.parent.mkdir(parents=True, exist_ok=True)
        with seen_file.open("a", encoding="utf-8") as fh:
            fh.write("".join(k + "\n" for *_, k in new))
    sha = send(repo, a.message)
    print(f"sent and read back: {sha}" if sha else "nothing changed since the last save")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
