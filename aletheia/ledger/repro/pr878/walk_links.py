"""#878 as MERGED (87eac24fa, after my confirm at e3b4d1684): the new `_markdown_files` walks THROUGH directory links on every machine. Real junctions.
usage: python -X utf8 -B walk_links.py <src folder of main at the #878 merge>"""
import sys, os, tempfile, pathlib, subprocess, time, builtins, io, json
root = pathlib.Path(tempfile.mkdtemp(prefix="walk878_")); shared = root / ".divineos-shared"; shared.mkdir(); home = root / "home"; home.mkdir()
os.environ["DIVINEOS_SHARED_DIR"] = str(shared); os.environ["HOME"] = str(home); os.environ["USERPROFILE"] = str(home)
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core import folder_registry as fr
opened = []; _open = builtins.open
def o(f, *a, **k):
    try: opened.append(str(pathlib.Path(f).resolve()).lower())
    except Exception: pass
    return _open(f, *a, **k)
builtins.open = o; io.open = o
def mk(p, text="# T\n\nbody\n"): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8"); return p
def jx(link, target):
    r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True); return link.exists()
reg = shared / "registry" / "folders.jsonl"
res = []
def case(n, ok, seen): res.append(ok); print(("PASS  " if ok else "FAIL  ") + n + "\n        saw: " + str(seen)[:240], flush=True)
dreams = root / "dreams"; mk(dreams / "d1.md", "# D1\n\nBODY-D1\n")
fr.register_folder(reg, dreams, whose="aria", kind="dreams", visibility="read")
def run():
    opened.clear(); prob = []; t0 = time.time(); items = fr.registered_items(reg, seat="aria", problems=prob); return items, prob, time.time() - t0
# 1 a loop: a junction inside the folder pointing at the folder's own parent
loop = dreams / "loop"; made = jx(loop, root)
items, prob, dt = run()
case("1 a junction that points back UP the tree (a loop) terminates", made and dt < 30, f"junction made={made}; {dt:.1f}s; items={len(items)}; problems={len(prob)}")
if loop.exists(): os.rmdir(loop)
# 2 a link to a large folder (3000 .md files) outside the root
big = root / "bigtree"
for i in range(3000): mk(big / f"n{i:04d}.md", f"# N{i}\n\nBODY-N{i}\n")
bl = dreams / "bigdoor"; made = jx(bl, big)
items, prob, dt = run()
leaked = [x for x in opened if "bigtree" in x and "n0" in x]
case("2 a link to a 3000-file folder OUTSIDE the root: no body opened; how long; how many lines it adds to 'problems'", made and not leaked, f"{dt:.1f}s; items={len(items)}; problem lines={len(prob)}; bodies opened outside={len(leaked)}")
bigproblems = len(prob)
if bl.exists(): os.rmdir(bl)
# 3 a link to a sibling folder INSIDE the root: each file once
inner = dreams / "inner"; mk(inner / "i1.md", "# I1\n\nBODY-I1\n"); il = dreams / "innerlink"; made = jx(il, inner)
items, prob, dt = run(); titles = sorted(i["title"] for i in items)
case("3 a link to a folder inside the same root: each file arrives ONCE", made and titles.count("I1") == 1, f"titles={titles}; problems={prob[:2]}")
if il.exists(): os.rmdir(il)
# 4 a link into the protected shelf with 300 files: no content opened; are the NAMES of his files said in the problem lines?
his = shared / "his"
for i in range(300): mk(his / f"private{i:03d}.md", f"# P{i}\n\nDAD-PRIVATE-{i}\n")
hl = dreams / "hisdoor"; made = jx(hl, his)
items, prob, dt = run()
opened_his = [x for x in opened if "his" in pathlib.Path(x).parts and "private" in x]
named = [p for p in prob if "private" in p]
case("4 a link into Dad's protected shelf (300 files): no file of his is opened", made and not opened_his, f"{dt:.1f}s; opened of his={len(opened_his)}; problem lines naming his files={len(named)}")
if named: print("        e.g. problem line:", named[0][:200])
if hl.exists(): os.rmdir(hl)
print(f"\n{sum(res)} of {len(res)} passed")
