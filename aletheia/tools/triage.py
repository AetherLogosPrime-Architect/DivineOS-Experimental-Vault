#!/usr/bin/env python
"""Run the receipt harness over a list of PRs, one at a time, and summarise what it found. Mechanical only: it judges
nothing and signs nothing. A line in the table means "the harness saw this", never "confirmed".

    python triage.py 745 849 850 ...      (no --full by default; pass --full to add the whole-suite step)

Writes ledger/receipts/TRIAGE-<date>.md and prints its path. A PR whose receipt run crashes or times out is
listed as such, never skipped.
"""
import datetime
import pathlib
import re
import subprocess
import sys
import time
import zoneinfo

SEAT = pathlib.Path(__file__).resolve().parent.parent
RECEIPTS = SEAT / "ledger" / "receipts"
HERE = pathlib.Path(__file__).resolve().parent


def newest_receipt(n):
    got = sorted(RECEIPTS.glob(f"PR-{n}-*.md"), key=lambda p: p.stat().st_mtime, reverse=True)
    return got[0] if got else None


def summarise(path):
    t = path.read_text(encoding="utf-8")
    g = lambda pat, d="?": (re.search(pat, t, re.S) or [None, d])[1]
    title = g(r"- title: (.*?)\n")
    state = g(r"- state: (.*?)\n")
    merge = g(r"## Merge onto base.*?\n- (.*?)\n")
    removed = g(r"- removed from main \(deleted, or renamed away\): (.*?)\n")
    lines_removed = re.findall(r"  - (\d+) line\(s\) removed: (.*?)\n", t)
    block = g(r"## Blockers the harness found\n(.*?)\n\n\*\*NOT A VERDICT", "")
    # read line by line: a regex that wanted a trailing newline silently dropped the LAST blocker of every list,
    # so every PR whose only blocker was 'full suite not run' read as 'none found' (caught 2026-12-20)
    blockers = [ln[2:].strip() for ln in block.splitlines() if ln.startswith("- ")]
    return dict(title=title, state=state, merge=merge, removed=removed, lines_removed=lines_removed, blockers=blockers)


def main(argv):
    full = False  # the whole suite is GitHub's job (his ask, 2026-12-30)
    resummarize = "--resummarize" in argv
    nums = [int(a) for a in argv if a.isdigit()]
    t0 = datetime.datetime.now(zoneinfo.ZoneInfo("America/Los_Angeles"))
    rows = []
    for n in nums:
        start = time.time()
        if resummarize:
            rec = newest_receipt(n)
            rows.append((n, 0, summarise(rec) if rec else None, "" if rec else "no receipt on disk"))
            continue
        cmd = [sys.executable, str(HERE / "receipt.py"), str(n)] + (["--full"] if full else [])
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
            rc, tail = p.returncode, (p.stdout + p.stderr)[-300:]
        except subprocess.TimeoutExpired:
            rc, tail = 124, "TIMED OUT after 30 minutes"
        secs = int(time.time() - start)
        rec = newest_receipt(n)
        if rc != 0 or rec is None:
            rows.append((n, secs, None, f"HARNESS DID NOT FINISH (exit {rc}): {tail.strip()[-160:]}"))
            continue
        rows.append((n, secs, summarise(rec), ""))
    out = RECEIPTS / f"TRIAGE-{t0:%Y-%m-%d}.md"
    L = [f"# Triage of {len(nums)} PRs (mechanical only; NOT verdicts)", "",
         f"**Written:** {datetime.datetime.now(zoneinfo.ZoneInfo('America/Los_Angeles')):%Y-%m-%d %H:%M} PT (machine clock). "
         f"Started {t0:%H:%M}. Full suite: {'yes' if full else 'NO (pass --full to add it)'}. "
         f"{'Rebuilt from receipts already on disk; nothing was re-run.' if resummarize else ''}", "",
         "Each line is what the harness saw. A blank blocker list means it found none, not that the PR is good. "
         "Every receipt ends with eight questions I still owe.", ""]
    for n, secs, s, err in rows:
        if s is None:
            L += [f"## #{n}: {err}", ""]
            continue
        L += [f"## #{n}: {s['title']}", f"- state: {s['state']}; merge onto main: {s['merge']}; {secs}s",
              f"- removed from main: {s['removed']}"]
        if s["lines_removed"]:
            L += ["- lines removed: " + "; ".join(f"{c} in {f}" for c, f in s["lines_removed"][:6])]
        L += ["- blockers: " + ("; ".join(s["blockers"]) if s["blockers"] else "(none found; not the same as confirmed)"), ""]
    out.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
