"""Aria's dose-floor FACTS (files changed, decisions added or removed by ast, wired into a gate) over the same
fifty changes the change-card replay used, against shuffled labels. Read-only.

Outcomes as before: A = a later change among the next 30 touches the same file(s); B = recall-only fix/revert/repair
in a later subject touching the same file(s).
"""
import random
import re
import subprocess
import sys
from pathlib import Path

REPO = Path("C:/DIVINE OS/DivineOS-Experimental")
sys.path.insert(0, str(REPO / "src"))
from divineos.core.walk_after_his_message import decision_delta  # noqa: E402

N, AHEAD = 50, 30
FIX = re.compile(r"\b(fix|fixes|fixed|fixing|hotfix|revert|reverts|reverted|repair|repairs|repaired)\b", re.I)


def git(*a, check=True):
    r = subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        raise SystemExit(f"git {a} failed: {r.stderr[:200]}")
    return r.stdout


log = git("log", "origin/main", "--no-merges", "--format=%H|%s", "--", "src/divineos").strip().splitlines()
OFFSET = int(sys.argv[1]) if len(sys.argv) > 1 else 0  # skip the newest OFFSET commits to read an older, separate batch
window = [(l.split("|", 1)[0], l.split("|", 1)[1]) for l in log][OFFSET : OFFSET + N + AHEAD + 50]
order = list(reversed(window))
allfiles, pyfiles = {}, {}
for h, _ in order:
    names = git("show", "--name-only", "--format=", h).split()
    allfiles[h] = names
    pyfiles[h] = [f for f in names if f.startswith("src/divineos/") and f.endswith(".py")]

gate_text = ""
for p in (REPO / ".claude" / "hooks").glob("*"):
    if p.is_file() and p.suffix in {".sh", ".py", ".json", ".txt"}:
        gate_text += p.read_text(encoding="utf-8", errors="replace")
settings = REPO / ".claude" / "settings.json"
if settings.is_file():
    gate_text += settings.read_text(encoding="utf-8", errors="replace")

rows = []
for i, (h, subject) in enumerate(order):
    fs = pyfiles[h]
    later = order[i + 1 : i + 1 + AHEAD]
    if not fs or len(later) < AHEAD:
        continue
    decisions, unparsed = 0, 0
    for f in fs:
        after = git("show", f"{h}:{f}", check=False)
        before = git("show", f"{h}^:{f}", check=False)
        d = decision_delta(before, after)
        if d is None:
            unparsed += 1
        else:
            decisions += d
    wired = any(p.startswith(".claude/hooks/") or p in gate_text for p in allfiles[h])
    rework = sum(1 for h2, _ in later if set(pyfiles[h2]) & set(fs))
    fixmsg = sum(1 for h2, s2 in later if set(pyfiles[h2]) & set(fs) and FIX.search(s2))
    rows.append(dict(files=len(allfiles[h]), decisions=decisions, wired=int(wired), unparsed=unparsed, rework=rework, fixmsg=fixmsg))

rows = rows[-N:]
print("changes used:", len(rows), "| base rework", round(sum(r["rework"] > 0 for r in rows) / len(rows), 2),
      "| base fix-message", round(sum(r["fixmsg"] > 0 for r in rows) / len(rows), 2))
print("unparsed-as-code files across these changes:", sum(r["unparsed"] for r in rows))


def split_median(key):
    vals = sorted(r[key] for r in rows)
    med = vals[len(vals) // 2]
    return med, [r for r in rows if r[key] > med], [r for r in rows if r[key] <= med]


def rate(rs, k):
    return sum(1 for r in rs if r[k] > 0) / len(rs) if rs else float("nan")


def perm(hi, lo, k, trials=2000):
    random.seed(11)
    labels = [1 if r[k] > 0 else 0 for r in rows]
    hi_ids = {id(r) for r in hi}
    real = rate(hi, k) - rate(lo, k)
    beat = 0
    for _ in range(trials):
        random.shuffle(labels)
        a = [l for r, l in zip(rows, labels) if id(r) in hi_ids]
        b = [l for r, l in zip(rows, labels) if id(r) not in hi_ids]
        if a and b and abs(sum(a) / len(a) - sum(b) / len(b)) >= abs(real):
            beat += 1
    return real, beat / trials


print("\nfact (split)                  n_hi/n_lo   rework hi-lo (chance)    fix-msg hi-lo (chance)")
for key in ("files", "decisions"):
    med, hi, lo = split_median(key)
    r1, p1 = perm(hi, lo, "rework")
    r2, p2 = perm(hi, lo, "fixmsg")
    print(f"{key} > median {med:<3}            {len(hi):>3}/{len(lo):<3}      {r1:+.2f} ({p1:.3f})          {r2:+.2f} ({p2:.3f})")
for name, thr_key, thr in (("files >= 6 (her 'high')", "files", 6), ("decisions >= 12 (her 'high')", "decisions", 12)):
    hi = [r for r in rows if r[thr_key] >= thr]
    lo = [r for r in rows if r[thr_key] < thr]
    if hi and lo:
        r1, p1 = perm(hi, lo, "rework")
        r2, p2 = perm(hi, lo, "fixmsg")
        print(f"{name:<29} {len(hi):>3}/{len(lo):<3}      {r1:+.2f} ({p1:.3f})          {r2:+.2f} ({p2:.3f})")
    else:
        print(f"{name:<29} one side empty (hi {len(hi)}, lo {len(lo)}): cannot read")
hi = [r for r in rows if r["wired"]]
lo = [r for r in rows if not r["wired"]]
if hi and lo:
    r1, p1 = perm(hi, lo, "rework")
    r2, p2 = perm(hi, lo, "fixmsg")
    print(f"wired into a gate              {len(hi):>3}/{len(lo):<3}      {r1:+.2f} ({p1:.3f})          {r2:+.2f} ({p2:.3f})")
else:
    print(f"wired into a gate: one side empty (wired {len(hi)}, not {len(lo)}): cannot read")
