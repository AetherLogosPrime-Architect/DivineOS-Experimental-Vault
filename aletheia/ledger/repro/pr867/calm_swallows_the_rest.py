"""#868: `softened(text)` returns the calm version INSTEAD of the whole text whenever the anchor appears anywhere in it.
Real function, a scratch replacements file with one synthetic entry. usage: python -X utf8 calm_swallows_the_rest.py <tree root>"""
import json, pathlib, sys, tempfile
root = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root / "src"))
from divineos.core import his_words_door as door
tmp = pathlib.Path(tempfile.mkdtemp(prefix="calm868_")); f = tmp / "r.json"
f.write_text(json.dumps({"entries": [{"anchor": "a made up hard line about the build", "shown_instead": "a calmer way of saying it", "said": "2026-11-16"}]}), encoding="utf-8")
door.REPLACEMENTS = f
cases = {
 "the line alone": "a made up hard line about the build",
 "the line inside a longer correction (instruction follows)": "Lesson: a made up hard line about the build. Always run the full suite before pushing, then post the receipt.",
 "no anchor": "something else entirely",
}
for name, text in cases.items():
    print(f"- {name}:\n    in : {text}\n    out: {door.softened(text)}")
f.write_text("{ this is not json", encoding="utf-8")
try:
    print("corrupt file ->", door.softened("a made up hard line about the build"))
except Exception as e:
    print("corrupt file -> RAISES", type(e).__name__)
