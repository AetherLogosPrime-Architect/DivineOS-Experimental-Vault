"""Rebuild the Change Map from GitHub's own state (adapted from Aria's workbench script; mine to run, 2026-12-29).
Prepares out.html beside live.html; publishing is a separate step, after reading what is new."""

import json
import pathlib
import re
import subprocess
import datetime

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / "local_only" / "changemap"
WORDS = ROOT / "aletheia_seat" / "ledger" / "changemap_words.json"
src, out = HERE / "live.html", HERE / "out.html"
out.unlink(missing_ok=True)  # a failed run must leave nothing to put up
html = src.read_text(encoding="utf-8")

# The saved file is the whole served page; the publisher adds its own wrapper, so keep only the body content.
body_start = html.index("<body>") + len("<body>")
body_end = html.rindex("</body>")
page = html[body_start:body_end]

prs = json.loads(re.search(r"const PRS = (\[.*?\]);\n", page, re.S).group(1))
by_n = {p["n"]: p for p in prs}

raw = subprocess.run(
    ["gh", "pr", "list", "--repo", "AetherLogosPrime-Architect/DivineOS-Experimental", "--state", "all", "--limit", "3000", "--json",
     "number,title,state,createdAt,mergedAt,closedAt,isDraft"],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout
live = json.loads(raw)


PLACEHOLDERS = ("not been written", "not written yet", "Added after the last update", "Title only")


def unwritten(p):
    """True when an entry has no plain words of its own."""
    text = (p.get("is") or "", p.get("did") or "")
    return not all(t.strip() for t in text) or any(x in t for t in text for x in PLACEHOLDERS)


def day(s):
    return (s or "")[:10]


changed = added = 0
for g in live:
    n = g["number"]
    s = g["state"]
    if n in by_n:
        p = by_n[n]
        new = (s, day(g["mergedAt"]), day(g["closedAt"]))
        if (p["s"], p["m"], p["x"]) != new:
            p["s"], p["m"], p["x"] = new
            changed += 1
    else:
        by_n[n] = {
            "n": n, "t": g["title"], "s": s, "c": day(g["createdAt"]), "m": day(g["mergedAt"]),
            "x": day(g["closedAt"]) or day(g["createdAt"]), "k": "new",
            "is": "", "did": "",
        }
        added += 1

words = json.loads(WORDS.read_text(encoding="utf-8")) if WORDS.is_file() else {}
for p in by_n.values():
    w = words.get(str(p["n"]))
    if w:
        p["is"], p["did"] = w["is"].strip(), w["did"].strip()

prs = sorted(by_n.values(), key=lambda p: p["n"])

# Dad, 2026-12-31: "The change map has all placeholder texts.." A page with one unwritten entry is not built.
missing = [p for p in prs if unwritten(p)]
todo = HERE / "todo.tsv"
if missing:
    todo.write_text("".join(f'{p["n"]}\t{p["t"]}\n' for p in missing), encoding="utf-8")
    raise SystemExit(f"NOT BUILT: {len(missing)} entries have no plain words. Write them into {WORDS.name}; numbers are in {todo}.")

page = re.sub(r"const PRS = \[.*?\];\n", lambda m: "const PRS = " + json.dumps(prs) + ";\n", page, count=1, flags=re.S)


def local_day(stamp):
    return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone().date()


def spoken(d):
    return d.strftime("%B %d").replace(" 0", " ")


since = datetime.date.today() - datetime.timedelta(days=2)
merged_since = [g for g in live if g["state"] == "MERGED" and local_day(g["mergedAt"]) >= since]
open_ready = [g for g in live if g["state"] == "OPEN" and not g["isDraft"]]
open_draft = [g for g in live if g["state"] == "OPEN" and g["isDraft"]]


def item(g, where):
    p = by_n[g["number"]]
    return {"n": g["number"], "name": p["is"], "is": "", "does": p["did"], "where": where}


rooms = [
    {"cls": "ready", "title": "Went in these last three days",
     "note": f"{len(merged_since)} changes that are now part of the system.",
     "items": [item(g, "Went in " + spoken(local_day(g["mergedAt"])) + ".") for g in sorted(merged_since, key=lambda g: g["mergedAt"], reverse=True)]},
    {"cls": "wait", "title": "Finished being built, not in yet",
     "note": f"{len(open_ready)} changes.",
     "items": [item(g, "Not in yet.") for g in sorted(open_ready, key=lambda g: g["number"])]},
    {"cls": "next", "title": "Still being built or checked",
     "note": f"{len(open_draft)} changes. Each still has its own steps ahead of it.",
     "items": [item(g, "Not finished.") for g in sorted(open_draft, key=lambda g: g["number"])]},
]
rooms = [r for r in rooms if r["items"]]
page = re.sub(r"const OPEN = \[.*?\];\n", lambda m: "const OPEN = " + json.dumps(rooms) + ";\n", page, count=1, flags=re.S)

now = datetime.datetime.now()
page = re.sub(r'const ASOF = "[^"]*";', 'const ASOF = "' + spoken(now) + now.strftime(", %Y") + '";', page, count=1)

# The page's own wording and card layout.
page = re.sub(r"<h2>Since this snapshot was taken</h2>.*?(?=<h2>Waiting right now</h2>)", "", page, count=1, flags=re.S)
page = page.replace("<h2>Waiting right now</h2>", "<h2>What is moving now</h2>")
page = page.replace('Each card says what the change is, what it does for you, and what it is waiting on.', 'Each card says what the change is about and where it stands.')
page = re.sub(r"""\+'<p><b>What it is\.</b> '\+esc\(o\.is\|\|p\.is\|\|""\)\+'</p>'\s*\+'<p><b>What it does\.</b> """, """+'<p><b>What it does.</b> """, page)
page = page.replace("<b>Waiting on.</b> ", "<b>Where it stands.</b> ")
page = page.replace("""<span class="t">'+esc(p.t)+'</span>""", """<span class="t">'+esc(p.is)+'</span>""")
page = page.replace("""+'<p><b>What it is.</b> '+esc(p.is||"")+'</p><p><b>What it did.</b> '""", """+'<p><b>What it did.</b> '""")
out.write_text(page, encoding="utf-8")
print("live PRs:", len(live), "| statuses changed:", changed, "| new added:", added,
      "| rooms:", len(merged_since), "merged since,", len(open_ready), "open,", len(open_draft), "drafts")
