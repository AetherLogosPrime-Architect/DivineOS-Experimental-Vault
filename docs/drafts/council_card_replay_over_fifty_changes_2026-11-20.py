"""Read-only replay: does a four-number card separate changes that were later reworked?

Changes = the last N commits on origin/main that touch src/divineos/**/*.py.
Card (per change, over the python files it touches): importers (max over files), branch-nodes delta
(AST If/For/While/Try/BoolOp/IfExp added or removed), prior commits to the same files in the 50 changes
before it, files touched.  Outcome: a LATER change among the next 30 touches the same file (rework),
plus a recall-only secondary of 'fix|revert|repair' in a later message touching the same file.
"""
import ast
import re
import subprocess
import sys
from collections import defaultdict

REPO = "C:/DIVINE OS/DivineOS-Experimental"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 50
AHEAD = 30


def git(*args, check=True):
    r = subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"git {args} failed: {r.stderr[:300]}")
    return r.stdout


log = git("log", "origin/main", "--no-merges", "--format=%H|%s", "--", "src/divineos").strip().splitlines()
commits = [(l.split("|", 1)[0], l.split("|", 1)[1]) for l in log]  # newest first
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0  # skip the newest OFFSET commits to read an older, separate batch
window = commits[OFFSET : OFFSET + N + AHEAD + 50]
print("commits on origin/main touching src/divineos:", len(commits), "| using", len(window))

files_of = {}
for h, _ in window:
    out = git("show", "--name-only", "--format=", h).split()
    files_of[h] = [f for f in out if f.startswith("src/divineos/") and f.endswith(".py")]

order = list(reversed(window))  # oldest first
idx = {h: i for i, (h, _) in enumerate(order)}

BRANCH = (ast.If, ast.For, ast.While, ast.Try, ast.BoolOp, ast.IfExp)


def branch_count(src):
    try:
        t = ast.parse(src)
    except SyntaxError:
        return None
    return sum(isinstance(n, BRANCH) for n in ast.walk(t))


def show(h, f):
    return git("show", f"{h}:{f}", check=False)


# importers on current origin/main tree
tree = git("ls-tree", "-r", "--name-only", "origin/main", "src/divineos").split()
py = [f for f in tree if f.endswith(".py")]
bodies = {f: git("show", f"origin/main:{f}", check=False) for f in py}


def importers(f):
    mod = f[len("src/"):-3].replace("/", ".")
    short = mod.rsplit(".", 1)[-1]
    pat = re.compile(rf"(from\s+{re.escape(mod)}\s+import|import\s+{re.escape(mod)}\b|from\s+{re.escape(mod.rsplit('.',1)[0])}\s+import\s+[^\n]*\b{re.escape(short)}\b)")
    return sum(1 for g, b in bodies.items() if g != f and pat.search(b))


rows = []
subjects = dict(window)
for h, _ in order:
    fs = files_of[h]
    i = idx[h]
    if i < 50 or i > len(order) - 1 - 0:
        pass
    if not fs:
        continue
    delta = 0
    for f in fs:
        after = show(h, f)
        before = show(h + "^", f)
        a, b = branch_count(after), branch_count(before) if before else 0
        if a is None or b is None:
            continue
        delta += abs(a - b)
    imp = max(importers(f) for f in fs)
    prior = sum(1 for h2, _ in order[max(0, i - 50): i] if set(files_of[h2]) & set(fs))
    later = order[i + 1: i + 1 + AHEAD]
    rework = sum(1 for h2, _ in later if set(files_of[h2]) & set(fs))
    fixmsg = sum(1 for h2, s2 in later if set(files_of[h2]) & set(fs) and re.search(r"\b(fix|revert|repair|hotfix)\w*", s2, re.I))
    rows.append(dict(h=h[:9], files=len(fs), importers=imp, branch=delta, prior=prior, later=len(later), rework=rework, fixmsg=fixmsg, subject=subjects[h][:60], full=len(later) == AHEAD))

# only changes with a full look-ahead window count, newest N of those
complete = [r for r in rows if r["full"]][-N:]
print("changes with a full", AHEAD, "commit look-ahead:", len(complete))
if len(complete) < 10:
    raise SystemExit("too few complete changes to read")


def split(key, rows):
    vals = sorted(r[key] for r in rows)
    med = vals[len(vals) // 2]
    hi = [r for r in rows if r[key] > med]
    lo = [r for r in rows if r[key] <= med]
    return med, lo, hi


def rate(rs, k):
    return (sum(1 for r in rs if r[k] > 0) / len(rs)) if rs else float("nan")


print(f"\nbase rate of rework (a later change to the same file within {AHEAD}): {rate(complete,'rework'):.2f}; fix-message (recall only): {rate(complete,'fixmsg'):.2f}")
for key in ("importers", "branch", "prior", "files"):
    med, lo, hi = split(key, complete)
    print(f"{key:10s} median {med:>4}: low n={len(lo):2d} rework {rate(lo,'rework'):.2f} fix {rate(lo,'fixmsg'):.2f} | high n={len(hi):2d} rework {rate(hi,'rework'):.2f} fix {rate(hi,'fixmsg'):.2f}")

# permutation check: does each split beat shuffled labels? (the earlier control below is trivially true by construction)
import random
random.seed(7)
print("\npermutation test (2000 shuffles of the outcome across the 50 changes), diff = high-group rate minus low-group rate:")
for key in ("importers", "branch", "prior", "files"):
    med, lo, hi = split(key, complete)
    for k in ("rework", "fixmsg"):
        real = rate(hi, k) - rate(lo, k)
        labels = [1 if r[k] > 0 else 0 for r in complete]
        hi_ids = {id(r) for r in hi}
        beat = 0
        for _ in range(2000):
            random.shuffle(labels)
            h = [l for r, l in zip(complete, labels) if id(r) in hi_ids]
            l_ = [l for r, l in zip(complete, labels) if id(r) not in hi_ids]
            if abs(sum(h) / len(h) - sum(l_) / len(l_)) >= abs(real):
                beat += 1
        print(f"  {key:10s} {k:7s} diff {real:+.2f}  shuffled-label chance of a gap this big: {beat/2000:.3f}")

# control: can the instrument find a case it should?  a change to a file that has MANY later touches must read as rework
many = [r for r in complete if r["rework"] >= 5]
print(f"\ncontrol: changes with >=5 later touches to the same file: {len(many)}; all counted as rework: {all(r['rework']>0 for r in many)}")
