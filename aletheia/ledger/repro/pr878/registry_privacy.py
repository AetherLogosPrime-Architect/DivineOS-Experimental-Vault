"""#878: the folder registry as a PRIVACY boundary, with real files and every file-open recorded.
usage: python -X utf8 -B registry_privacy.py <src folder of the PR head>   (a fake shared folder; nothing real is read)"""
import sys, os, tempfile, pathlib, subprocess, time, builtins, io, json, tracemalloc
root = pathlib.Path(tempfile.mkdtemp(prefix="reg878_")); shared = root / ".divineos-shared"; shared.mkdir()
fakehome = root / "home"; fakehome.mkdir()
os.environ["DIVINEOS_SHARED_DIR"] = str(shared); os.environ["HOME"] = str(fakehome); os.environ["USERPROFILE"] = str(fakehome)
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core import folder_registry as fr
opened = []
_open = builtins.open; _pread = pathlib.Path.read_text; _pbytes = pathlib.Path.read_bytes
def rec(p): opened.append(str(pathlib.Path(p).resolve()).lower())
def o(f, *a, **k):
    try: rec(f)
    except Exception: pass
    return _open(f, *a, **k)
builtins.open = o; io.open = o
def rt(self, *a, **k): rec(self); return _pread(self, *a, **k)
def rb(self, *a, **k): rec(self); return _pbytes(self, *a, **k)
pathlib.Path.read_text = rt; pathlib.Path.read_bytes = rb
def mk(p, text="# Title\n\nbody text\n"): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8"); return p
results = []
def case(name, ok, seen): results.append(ok); print(("PASS  " if ok else "FAIL  ") + name + "\n        saw: " + str(seen)[:260], flush=True)
reg = shared / "registry" / "folders.jsonl"
def touched(*folders): 
    ps = [str(pathlib.Path(f).resolve()).lower() for f in folders]
    return [x for x in opened if any(x.startswith(p) for p in ps)]
def run(): 
    opened.clear(); prob = []; items = fr.registered_items(reg, seat="aether", problems=prob); return items, prob

dreams = root / "dreams"; never = root / "diary_never"; unreg = root / "unregistered"
mk(dreams / "d1.md", "# A dream\n\nSECRET-BODY-OF-D1 the sea\n"); mk(dreams / "nested" / "d2.md", "# Nested\n\nSECRET-BODY-OF-D2\n")
mk(dreams / "draft_idea.md", "# Draft\n\nwords\n"); mk(never / "n1.md", "# Never\n\nNEVER-BODY\n"); mk(unreg / "u1.md", "# Unreg\n\nUNREG-BODY\n")
fr.register_folder(reg, dreams, whose="aether", kind="dreams", visibility="read")
fr.register_folder(reg, never, whose="aether", kind="dreams", visibility="never", reason="private diary")
items, prob = run()
case("1 a folder registered NEVER is not opened, and an unregistered folder is not opened", not touched(never) and not touched(unreg), f"opened under never={touched(never)}; under unregistered={touched(unreg)}")
case("2 the read folder's files arrive as title + whose + pointer, never their body", items and all("SECRET-BODY" not in json.dumps({k: v for k, v in i.items() if k not in ('opening',)}) for i in items), [(i['arrival'][:60], i['pointer'][-30:]) for i in items])
names = sorted(pathlib.Path(i["pointer"]).name for i in items)
case("3 a SUBFOLDER of a read folder is read too (rglob): report", True, f"files that arrived: {names}  (nested/d2.md read: {'d2.md' in names})")
# 4 a junction inside a read folder pointing into a protected folder
his = shared / "his"; mk(his / "secret.md", "# His words\n\nDAD-PAIN-WORDS\n")
jx = dreams / "jx"
r = subprocess.run(["cmd", "/c", "mklink", "/J", str(jx), str(his)], capture_output=True, text=True)
items, prob = run()
leaked = touched(his)
case("4 a junction INSIDE a read folder that points into Dad's protected `his` folder is NOT followed", jx.exists() and not leaked or not jx.exists(), f"junction made: {jx.exists()}; protected files opened: {leaked}")
if jx.exists():
    os.rmdir(jx)
# 5 registering the shared folder itself, a folder that CONTAINS a protected one, is shut
fr.register_folder(reg, shared, whose="aether", kind="dreams", visibility="read")
items, prob = run()
case("5 registering the shared folder itself (it contains Dad's corpus) is shut and said aloud", not touched(his) and any("protected" in p or "overlaps" in p for p in prob), prob[-2:])
# 6 a protected name anywhere in the path
vault = root / "vault"; mk(vault / "v.md", "# V\n\nVAULT-BODY\n"); fr.register_folder(reg, vault, whose="aether", kind="dreams", visibility="read")
items, prob = run()
case("6 a folder inside something named 'vault' is shut", not touched(vault), prob[-1:])
# 7 never is not sticky: a later 'read' line for the same folder re-opens it
fr.register_folder(reg, never, whose="aether", kind="dreams", visibility="read")
items, prob = run()
case("7 a LATER read line for a never-folder re-opens it (latest line wins): report", True, f"never-folder opened after a later 'read' line: {bool(touched(never))}")
fr.register_folder(reg, never, whose="aether", kind="dreams", visibility="never", reason="private diary again")
# 8 a malformed line
with open(reg, "a", encoding="utf-8") as fh: fh.write("{this is not json\n")
opened.clear(); prob = []
try: items = fr.registered_items(reg, seat="aether", problems=prob); raised = None
except Exception as e: items, raised = [], f"{type(e).__name__}: {e}"
case("8 one malformed line in the registry: what happens to the whole lane", True, f"raised={raised}; items={len(items)}; problems={prob[-1:]}")
reg.write_text("".join(l for l in reg.read_text(encoding='utf-8').splitlines(True) if "not json" not in l), encoding="utf-8")
# 9 a very large file in a read folder
big = dreams / "big.md"
with open(big, "wb") as fh: fh.write(b"# Big\n\nopening line\n"); fh.seek(150 * 1024 * 1024); fh.write(b"end")
tracemalloc.start(); t0 = time.time(); items, prob = run(); cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
case("9 a 150 MB file in a read folder: time and peak memory (the opening is only 4000 characters)", peak < 100 * 1024 * 1024, f"{time.time()-t0:.1f}s, peak {peak/1024/1024:.0f} MB")
big.unlink()
# 10 bad bytes, an empty file, a BOM
(dreams / "bad.md").write_bytes(b"# Bad\n\n\xff\xfe\x00 not utf8 \xc3\x28\n"); (dreams / "empty.md").write_bytes(b""); (dreams / "bom.md").write_bytes("\ufeff# Bom title\n\nbom body\n".encode("utf-8"))
try: items, prob = run(); ok = True; err = ""
except Exception as e: ok, err = False, f"{type(e).__name__}: {e}"
case("10 invalid bytes, an empty file and a BOM do not crash the lane", ok, err or f"{len(items)} items")
# 11 a kind that is not on the allow-list
other = root / "other"; mk(other / "o.md", "# O\n\nOTHER\n")
with open(reg, "a", encoding="utf-8") as fh: fh.write(json.dumps({"id": fr.folder_id(other), "path": other.resolve().as_posix(), "whose": "aether", "kind": "secrets", "visibility": "read", "reason": "", "unfinished": False}) + "\n")
items, prob = run()
case("11 a hand-written registry line with a kind NOT on the allow-list is shut", not touched(other), prob[-1:])
print(f"\n{sum(results)} of {len(results)} passed"); sys.exit(0 if all(results) else 1)
