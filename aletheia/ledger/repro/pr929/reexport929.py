import ast, subprocess, collections, pathlib
def g(*a): return subprocess.run(["git",*a],capture_output=True,text=True,encoding="utf-8",errors="replace").stdout
files=g("ls-tree","-r","--name-only","origin/main").split("\n")
src=[f for f in files if f.startswith("src/divineos/") and f.endswith(".py")]
tests=[f for f in files if f.startswith("tests/") and f.endswith(".py") and "/_archive/" not in f]
def parse(path):
    try: return ast.parse(g("show",f"origin/main:{path}"))
    except Exception: return None
# 1. which package __init__ files re-export names from their own submodules, and which names -> defining module
reexp={}   # (package, name) -> submodule it comes from
for p in src:
    if not p.endswith("/__init__.py"): continue
    pkg=p[:-len("/__init__.py")].replace("/",".")[len("src/"):]
    t=parse(p)
    if not t: continue
    for n in ast.walk(t):
        if isinstance(n,ast.ImportFrom) and n.module is not None or (isinstance(n,ast.ImportFrom) and n.level):
            mod=(n.module or "")
            if n.level>=1:   # relative: from .x import a
                sub=mod.split(".")[0] if mod else None
                if sub:
                    for a in n.names: reexp[(pkg,a.asname or a.name)]=f"{pkg}.{sub}"
            elif mod.startswith(pkg+"."):
                sub=mod[len(pkg)+1:].split(".")[0]
                for a in n.names: reexp[(pkg,a.asname or a.name)]=f"{pkg}.{sub}"
pk={p for p,_ in reexp}
print(f"packages whose __init__ re-exports names from submodules: {len(pk)}; re-exported names: {len(reexp)}")
# 2. tests that import such a name from the PACKAGE (not from the submodule): invisible to the defining module's guard
hidden=collections.Counter(); direct=0; total=0
for t in tests:
    tree=parse(t)
    if not tree: continue
    for n in ast.walk(tree):
        if isinstance(n,ast.ImportFrom) and n.module and n.level==0:
            for a in n.names:
                total+=1
                key=(n.module,a.name)
                if key in reexp: hidden[reexp[key]]+=1
print(f"from-imports in tests: {total}; of those, importing a RE-EXPORTED name from its package: {sum(hidden.values())} (into {len(hidden)} defining submodules)")
print("top defining modules whose tests would be invisible to a one-level search (count of test imports through the package):")
for m,c in hidden.most_common(8): print(f"   {c:4d}  {m}")
