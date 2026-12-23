import json, pathlib, time, re, collections
home = pathlib.Path.home()
H = "THE PAST ON THIS (memory link)"
def texts(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from texts(v)
    elif isinstance(o, list):
        for v in o: yield from texts(v)
for d in (home/".claude"/"projects").glob("C--DIVINE-OS*"):
    for p in d.glob("*.jsonl"):
        if time.time() - p.stat().st_mtime > 3*86400: continue
        kinds = collections.Counter(); seen = {}; turns = 0; first = None
        for line in open(p, encoding="utf-8", errors="replace"):
            try: j = json.loads(line)
            except ValueError: continue
            a = j.get("attachment") or {}
            if a.get("hookEvent") != "UserPromptSubmit" and a.get("hookName") != "UserPromptSubmit": continue
            turns += 1
            blob = "\n".join(texts(a.get("content") or a.get("stdout") or ""))
            if H not in blob: continue
            kinds[a.get("type")] += 1
            ts = (j.get("timestamp") or "")[:19]
            if ts >= "2026-12-21": seen[ts] = blob
        labels = collections.Counter(); sizes = []; example = []
        for blob in seen.values():
            part = blob[blob.index(H):]
            sizes.append(len(part))
            heads = re.findall(r"^(?:##+ .*|\[[^\]]{3,60}\]|- \[?[a-z ]{3,20}[\]:/].{0,0})", part, re.M)
            labels.update(h[:60] for h in heads)
            example = part.splitlines()[:8]
        print("S", d.name[-26:], "prompt-hook records", turns, "with link block", dict(kinds), "distinct times", len(seen), "median chars", sorted(sizes)[len(sizes)//2] if sizes else 0)
        print("S labels", labels.most_common(8))
        print("S shape", [l[:110] for l in example])
