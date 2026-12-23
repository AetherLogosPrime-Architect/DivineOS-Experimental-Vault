"""#934: the cases Aria told me to try, plus ones of mine, on real junctions/symlinks. What does the problem list SAY, and does any name from under a protected place appear in it, and is a body ever opened?
usage: python -X utf8 -B pr934_try_to_break.py <src folder of the merged tree>"""
import sys, os, tempfile, pathlib, subprocess, builtins, io
root = pathlib.Path(tempfile.mkdtemp(prefix="b934_")); shared = root / ".divineos-shared"; shared.mkdir(); home = root / "home"; home.mkdir()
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
def jx(link, target): subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, text=True); return link.exists()
reg = shared / "registry" / "folders.jsonl"
dreams = root / "dreams"; mk(dreams / "d1.md", "# D1\n\nBODY-D1\n"); fr.register_folder(reg, dreams, whose="aria", kind="dreams", visibility="read")
def run():
    opened.clear(); prob = []; items = fr.registered_items(reg, seat="aria", problems=prob); return items, prob
def show(n, items, prob, secret):
    leaked = [p for p in prob if secret in p.lower()]; bodies = [x for x in opened if secret in x and x.endswith(".md")]
    print(f"{'OK  ' if not leaked and not bodies else 'LEAK'} {n}\n      items={[i['title'] for i in items]} problem lines={len(prob)} names-with-'{secret}' in lines={len(leaked)} bodies opened={len(bodies)}")
    for p in prob[:3]: print("      |", p[:170].replace(str(root).replace("\\", "/"), "<root>"))
# A. her case: a link with an innocent name pointing at a vault-named folder INSIDE the root (files under it)
vf = dreams / "vault"; [mk(vf / f"secretvaultfile{i}.md", f"# S{i}\n\nVAULT-BODY-{i}\n") for i in range(5)]
al = dreams / "shelf"; made = jx(al, vf); items, prob = run(); show("A innocent-named link -> vault-named folder inside the root", items, prob, "secretvaultfile")
if al.exists(): os.rmdir(al)
# B. the same but the link is the ONLY door (the real vault folder is outside the root, link inside points to a vault-named folder elsewhere)
out_vault = root / "elsewhere" / "myvault"; [mk(out_vault / f"outsecret{i}.md") for i in range(5)]
bl = dreams / "door"; made = jx(bl, out_vault); items, prob = run(); show("B innocent-named link -> vault-named folder OUTSIDE the root", items, prob, "outsecret")
if bl.exists(): os.rmdir(bl)
# C. a directory link named like a markdown file (x.md) pointing out, and one pointing in
mk(root / "elsewhere" / "plain" / "p1.md", "# P1\n\nBODY-P1\n")
cl = dreams / "x.md"; made = jx(cl, root / "elsewhere" / "plain"); items, prob = run(); show("C a directory link NAMED x.md pointing out of the root", items, prob, "p1.md")
if cl.exists(): os.rmdir(cl)
inner = dreams / "innerdir"; mk(inner / "i1.md", "# I1\n\nBODY-I1\n"); cl2 = dreams / "y.md"; made = jx(cl2, inner); items, prob = run(); show("C2 a directory link NAMED y.md pointing INTO the root", items, prob, "zzz")
if cl2.exists(): os.rmdir(cl2)
# D. dream 68: a file whose own title says vault arrives; a folder named with vault is said once
mk(dreams / "068_a_pantry_that_was_a_vault.md", "# Pantry\n\nBODY-68\n"); items, prob = run(); print("D dream 68 title arrives:", "Pantry" in [i["title"] for i in items])
# E. a dangling link (target gone)
tgt = root / "gone_target"; tgt.mkdir(); dl = dreams / "dangling"; made = jx(dl, tgt); tgt.rmdir(); items, prob = run(); show("E a dangling directory link", items, prob, "zzz")
if dl.exists(): os.rmdir(dl)
# F. a FILE symlink / hard copy of a protected-shelf file named innocently inside the root
his = shared / "his"; mk(his / "dadsecret.md", "# DS\n\nDAD-PRIVATE\n")
try:
    fl = dreams / "innocent.md"; os.symlink(his / "dadsecret.md", fl); items, prob = run(); show("F a FILE symlink to a file on his shelf", items, prob, "dadsecret"); fl.unlink()
except OSError as e: print("F skipped: symlink privilege:", type(e).__name__)
