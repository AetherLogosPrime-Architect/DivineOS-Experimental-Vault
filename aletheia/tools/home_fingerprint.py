#!/usr/bin/env python
"""Read-only fingerprint of a directory tree: path, size, mtime and sha256 of every file. Never writes inside the tree.

    python home_fingerprint.py snap <dir> <out.json>
    python home_fingerprint.py diff <before.json> <after.json>

Made for the VOID's "hello room" proof. IMPORTANT LIMIT: a live home (~/.divineos) is written to by the family's
normal work, so "nothing changed" is only meaningful when the house is quiet. diff says WHICH files changed so a reader
can judge whether the room could have done it. Unreadable files are recorded as UNREADABLE, never skipped silently.
"""
import hashlib
import json
import os
import sys
import time


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def snap(root, out):
    files, bad = {}, []
    t0 = time.time()
    for d, _, names in os.walk(root):
        for n in names:
            p = os.path.join(d, n)
            rel = os.path.relpath(p, root).replace("\\", "/")
            try:
                st = os.stat(p)
                files[rel] = {"size": st.st_size, "mtime": st.st_mtime, "sha256": sha(p)}
            except OSError as e:
                files[rel] = {"UNREADABLE": f"{type(e).__name__}: {e}"}
                bad.append(rel)
    meta = {"root": root, "taken": time.strftime("%Y-%m-%d %H:%M:%S"), "files": len(files), "unreadable": len(bad),
            "seconds": round(time.time() - t0, 1)}
    with open(out, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "files": files}, f)
    print(json.dumps(meta))
    return 0


def diff(a, b):
    A, B = json.load(open(a, encoding="utf-8")), json.load(open(b, encoding="utf-8"))
    fa, fb = A["files"], B["files"]
    added = sorted(set(fb) - set(fa))
    gone = sorted(set(fa) - set(fb))
    changed = sorted(k for k in set(fa) & set(fb) if fa[k] != fb[k] and (fa[k].get("sha256") != fb[k].get("sha256")))
    unreadable = sorted(k for k in set(fa) | set(fb) if "UNREADABLE" in fa.get(k, {}) or "UNREADABLE" in fb.get(k, {}))
    print(f"before {A['meta']['taken']} ({A['meta']['files']} files)  after {B['meta']['taken']} ({B['meta']['files']} files)")
    print(f"added {len(added)}  gone {len(gone)}  content changed {len(changed)}  unreadable-in-either {len(unreadable)}")
    for label, rows in (("ADDED", added), ("GONE", gone), ("CHANGED", changed), ("UNREADABLE", unreadable)):
        for r in rows[:25]:
            print(f"  {label}: {r}")
    same = not (added or gone or changed or unreadable)
    print("IDENTICAL" if same else "DIFFERENT (read the list: was the house quiet?)")
    return 0 if same else 1


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "snap":
        raise SystemExit(snap(sys.argv[2], sys.argv[3]))
    if len(sys.argv) == 4 and sys.argv[1] == "diff":
        raise SystemExit(diff(sys.argv[2], sys.argv[3]))
    raise SystemExit(__doc__)
