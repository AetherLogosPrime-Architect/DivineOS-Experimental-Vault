"""Rebuild the Change Map from GitHub's own state (adapted from Aria's workbench script; mine to run, 2026-12-29).
Prepares out.html beside live.html; publishing is a separate step, after reading what is new."""

import json
import pathlib
import re
import subprocess
import datetime

HERE = pathlib.Path(__file__).resolve().parents[2] / "local_only" / "changemap"
src, out = HERE / "live.html", HERE / "out.html"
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
            "is": "Added after the last update of this map",
            "did": "Its plain-words explanation has not been written yet; the title is the only description here.",
        }
        added += 1

prs = sorted(by_n.values(), key=lambda p: p["n"])
page = re.sub(r"const PRS = \[.*?\];\n", lambda m: "const PRS = " + json.dumps(prs) + ";\n", page, count=1, flags=re.S)

# Rebuild the "waiting right now" rooms from GitHub's state only, honestly labelled.
import time
last = re.search(r'const ASOF = "([A-Z][a-z]+ \d+, \d{4})', page)
since = time.strftime("%Y-%m-%d", time.strptime(last.group(1), "%B %d, %Y")) if last else "2026-12-07"
since_words = last.group(1) if last else "the last rebuild"
merged_since = [g for g in live if g["state"] == "MERGED" and day(g["mergedAt"]) >= since]
open_ready = [g for g in live if g["state"] == "OPEN" and not g["isDraft"]]
open_draft = [g for g in live if g["state"] == "OPEN" and g["isDraft"]]


def item(g, where):
    return {"n": g["number"], "name": g["title"], "is": "Title only; explanation not written yet.", "does": "", "where": where}


# A claim about what is waiting on Dad is only written when the data makes it true (Dad 2026-11-10:
# "nothing is waiting on you" is a fact only if checked; "nothing needs you" is never written).
every_one_is_a_draft = all(g["isDraft"] and g["state"] == "OPEN" for g in open_draft)
if every_one_is_a_draft:
    draft_claim = ("No yes from you is waiting on any of these, because a draft still has its own steps ahead of it "
                   "before it asks you for one (checked: all %d are open drafts on GitHub). " % len(open_draft))
else:
    draft_claim = "Not every item here is a draft on GitHub, so nothing is claimed about whether a yes is waiting. "

rooms = [
    {"cls": "ready", "title": "Went in since the last update",
     "note": f"{len(merged_since)} changes merged on or after {since_words}, read from GitHub on the date shown above.",
     "items": [item(g, "Merged " + day(g["mergedAt"]) + ".") for g in sorted(merged_since, key=lambda g: g["mergedAt"], reverse=True)]},
    {"cls": "wait", "title": "Open and out of draft",
     "note": "Open pull requests that are no longer drafts. Who each one is waiting on was NOT re-judged in this rebuild: October 31 was the last time that was worked out by hand.",
     "items": [item(g, "Open, not a draft.") for g in sorted(open_ready, key=lambda g: g["number"])]},
    {"cls": "next", "title": "Drafts and branches",
     "note": "Drafts only. " + draft_claim + "Whether any of them matters to you is a different question and was NOT re-judged in this rebuild.",
     "items": [item(g, "Draft.") for g in sorted(open_draft, key=lambda g: g["number"])]},
]
page = re.sub(r"const OPEN = \[.*?\];\n", lambda m: "const OPEN = " + json.dumps(rooms) + ";\n", page, count=1, flags=re.S)

now = datetime.datetime.now().strftime("%B %d, %Y, %H:%M").replace(" 0", " ")
page = re.sub(r'const ASOF = "[^"]*";', 'const ASOF = "' + now + ' (statuses and rooms rebuilt from GitHub; who-is-waiting-on-whom last judged by hand October 31)";', page, count=1)

out.write_text(page, encoding="utf-8")
print("live PRs:", len(live), "| statuses changed:", changed, "| new added:", added,
      "| rooms:", len(merged_since), "merged since,", len(open_ready), "open,", len(open_draft), "drafts")
