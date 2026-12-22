"""#868 new head: a row shown as his calm version says how many of its other words are held back (never the words).
Real `_calm_or_same`, a scratch replacements file with synthetic entries. usage: python -X utf8 calm_count.py <tree root>"""
import json, pathlib, sys, tempfile
root = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "src"))
from divineos.core import his_words_door as door
from divineos.core import memory_linkage_retriever as r
tmp = pathlib.Path(tempfile.mkdtemp(prefix="calmcount_")); f = tmp / "r.json"
ANCH = "a made up hard line about the build"      # 7 words
f.write_text(json.dumps({"entries": [
    {"anchor": ANCH, "shown_instead": "a calmer way of saying it", "said": "2026-11-16"},
    {"anchor": "another invented hard line", "shown_instead": "the second calm line", "said": ""}]}), encoding="utf-8")
door.REPLACEMENTS = f
def n(words): return " ".join(f"w{i}" for i in range(words))
cases = [
 ("anchor alone",                         ANCH, 0),
 ("anchor + 7 words (below the line)",    f"{ANCH} {n(7)}", 7),
 ("anchor + 8 words (at the line)",       f"{ANCH} {n(8)}", 8),
 ("anchor + 30 words",                    f"{ANCH} {n(30)}", 30),
 ("words before the anchor, 12",          f"{n(12)} {ANCH}", 12),
 ("anchor in CAPS and punctuation + 9",   f"{ANCH.upper()}!!! {n(9)}", 9),
 ("second entry + 10 words",              f"another invented hard line {n(10)}", 10),
 ("no anchor, long text",                 n(40), 0),
]
bad = 0
for name, text, extra in cases:
    out = r._calm_or_same(text)
    noted = "more words of this row are held back" in out
    shown_count = None
    if noted:
        shown_count = int(out.split("[")[-1].split(" more words")[0])
    want_note = extra >= 8
    if name.startswith("no anchor"):
        leak = False  # nothing matched: the text must come back UNCHANGED, which is not a leak
        ok0 = (out == text)
    else:
        ok0 = True
        leak = any(f"w{i}" in out for i in range(40)) or "hard line" in out.replace("a calmer way", "")
    ok = ok0 and (noted == want_note) and (not noted or shown_count == extra) and not leak
    bad += not ok
    print(("ok  " if ok else "BAD ") + f"{name:40s} noted={noted} count={shown_count} (extra words {extra}) leaks_words={leak}")
print("problems:", bad)
