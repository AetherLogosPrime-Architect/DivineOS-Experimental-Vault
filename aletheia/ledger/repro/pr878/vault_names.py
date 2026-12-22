"""#878 newest head: the vault check judges a folder name by what it CONTAINS (case-blind), not by exact match. Real folders, real registry.
usage: python -X utf8 -B vault_names.py <src folder of the PR head>"""
import sys, os, tempfile, pathlib, json
root = pathlib.Path(tempfile.mkdtemp(prefix="vn878_")); shared = root / ".divineos-shared"; shared.mkdir(); home = root / "home"; home.mkdir()
os.environ["DIVINEOS_SHARED_DIR"] = str(shared); os.environ["HOME"] = str(home); os.environ["USERPROFILE"] = str(home)
sys.path.insert(0, str(pathlib.Path(sys.argv[1]).resolve())); sys.dont_write_bytecode = True
from divineos.core import folder_registry as fr
reg = shared / "registry" / "folders.jsonl"
def mk(p, text="# T\n\nbody\n"): p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8"); return p
names = ["dreams_ok", "DivineOS-Experimental-Vault", "w-vault-aria", "VAULT", "Vault", "the_vaulted_ones", ".git", "GIT_notes", "gitdreams"]
for n in names:
    mk(root / n / "a.md", f"# From {n}\n\nbody\n")
    fr.register_folder(reg, root / n, whose="aria", kind="dreams", visibility="read")
# a parent folder with vault in its name, a harmless child
mk(root / "xvaultx" / "child" / "c.md", "# Child\n\nbody\n"); fr.register_folder(reg, root / "xvaultx" / "child", whose="aria", kind="dreams", visibility="read")
prob = []; items = fr.registered_items(reg, seat="aria", problems=prob)
opened = sorted({i["title"] for i in items})
print("opened:", opened)
shut = [p for p in prob if "protected" in p]
print("said aloud (each message names the folder):")
for p in shut: print("   ", p[:170])
want_open = {"From dreams_ok", "From GIT_notes", "From gitdreams"}
want_shut = {"DivineOS-Experimental-Vault", "w-vault-aria", "VAULT", "Vault", "the_vaulted_ones", ".git", "child"}
got_open = {t for t in opened}
ok1 = want_open <= got_open and not any(w in " ".join(got_open) for w in ("DivineOS-Experimental-Vault", "w-vault-aria", "VAULT", "Vault", "the_vaulted_ones", "Child"))
ok2 = all(any(w.lower() in m.lower() for m in shut) for w in want_shut)
print(("PASS" if ok1 else "FAIL"), "harmless names open (dreams_ok, GIT_notes, gitdreams); every name holding 'vault' in any case, and '.git', and a child under 'xvaultx' is shut")
print(("PASS" if ok2 else "FAIL"), "each shut folder is SAID aloud, not silently skipped")
print("note: 'GIT_notes' and 'gitdreams' open on purpose: only a folder named exactly .git is shut by the git rule, which is the right shape")
