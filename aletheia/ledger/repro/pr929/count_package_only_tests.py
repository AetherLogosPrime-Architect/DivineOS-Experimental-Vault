import ast, pathlib, sys, collections
root=pathlib.Path(".")
SH=pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/shim929")
init=root/"src/divineos/core/knowledge/__init__.py"
t=ast.parse(init.read_text(encoding="utf-8"))
reexp={}
for n in ast.walk(t):
    if isinstance(n,ast.ImportFrom):
        mod=n.module or ""
        sub=mod.split(".")[0] if n.level>=1 else (mod[len("divineos.core.knowledge."):].split(".")[0] if mod.startswith("divineos.core.knowledge.") else None)
        if sub:
            for a in n.names: reexp[a.asname or a.name]=sub
from_base={k for k,v in reexp.items() if v=="_base"}
print(f"names the knowledge package re-exports from _base: {len(from_base)}")
E=set(); D=set()
for p in root.glob("tests/**/*.py"):
    if "_archive" in p.parts: continue
    try: tree=ast.parse(p.read_text(encoding="utf-8"))
    except Exception: continue
    rel=p.as_posix()
    for n in ast.walk(tree):
        if isinstance(n,ast.ImportFrom) and n.module=="divineos.core.knowledge" and any(a.name in from_base for a in n.names): E.add(rel)
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            names=[getattr(n,"module",None) or ""]+[a.name for a in n.names]
            if any("_base" in x.split(".") for x in names if x): D.add(rel)
print(f"test files that reach _base only through the package (from divineos.core.knowledge import <name from _base>): {len(E)}")
print(f"test files that name _base directly in an import: {len(D)}")
only=E-D
print(f"  of the package-only ones, files that do NOT also name _base directly: {len(only)}")
for s in ("main","cf68","c088"):
    sel={l.strip().replace('\\','/') for l in open(SH/f"selected_{s}.txt",encoding="utf-8") if l.strip()}
    print(f"script {s:5s}: selected {len(sel):3d} files; reaches {len(E&sel):3d} of the {len(E)} package-only test files ({len(only&sel)} of {len(only)} that name _base nowhere)")
