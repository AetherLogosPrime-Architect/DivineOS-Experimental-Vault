"""#878 new head: the 150 MB file must still ARRIVE (read only as far as its opening needs), not be silently skipped.
usage: python -X utf8 -B big_file_arrives.py <src folder of the PR head>"""
import sys, os, tempfile, pathlib, time, tracemalloc
root = pathlib.Path(tempfile.mkdtemp(prefix="big878_")); shared = root / ".divineos-shared"; shared.mkdir(); home = root / "home"; home.mkdir()
os.environ["DIVINEOS_SHARED_DIR"] = str(shared); os.environ["HOME"] = str(home); os.environ["USERPROFILE"] = str(home)
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core import folder_registry as fr
d = root / "dreams"; d.mkdir()
(d / "small.md").write_text("# Small\n\nhello\n", encoding="utf-8")
big = d / "big.md"
with open(big, "wb") as fh:
    fh.write(b"# The big one\n\nits opening line is here\n"); fh.seek(150 * 1024 * 1024); fh.write(b"end of a 150 MB file")
reg = shared / "registry" / "folders.jsonl"
fr.register_folder(reg, d, whose="aria", kind="dreams", visibility="read")
tracemalloc.start(); t0 = time.time(); prob = []
items = fr.registered_items(reg, seat="aria", problems=prob)
cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
got = {pathlib.Path(i["pointer"]).name: i for i in items}
print("arrived:", sorted(got), "| problems:", prob)
b = got.get("big.md")
print("big.md title:", repr(b["title"][:50]) if b else None, "| opening chars:", len(b.get("opening", "")) if b else None)
print(f"time {time.time()-t0:.2f}s, peak {peak/1024/1024:.1f} MB")
print("file_key bounded too:", end=" ")
tracemalloc.start(); k = fr.file_key(big) if hasattr(fr, "file_key") else None; cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
print(f"{k!r:.40} peak {peak/1024/1024:.1f} MB")
