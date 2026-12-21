import ast, tokenize, io, re, collections
D=r"C:/Users/aethe/Documents/Aletheia/local_only/p850/"
old=open(D+'old_gate.py',encoding='utf-8').read(); new=open(D+'new_gate.py',encoding='utf-8').read()
def blank(tree):
    for n in ast.walk(tree):
        if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) \
           and isinstance(getattr(n.body[0],'value',None),ast.Constant) and isinstance(n.body[0].value.value,str):
            n.body[0].value.value=''
    return tree
print("HIS CLAIM, redone by me: syntax trees equal with docstrings blanked:", ast.dump(blank(ast.parse(old)))==ast.dump(blank(ast.parse(new))))
def strings(tree):
    doc=set(); out=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(getattr(n.body[0],'value',None),ast.Constant): doc.add(id(n.body[0].value))
    for n in ast.walk(tree):
        if isinstance(n,ast.Constant) and isinstance(n.value,str) and id(n) not in doc: out.append(n.value)
    return out
so,sn=strings(ast.parse(old)),strings(ast.parse(new))
print(f"non-docstring string constants (deny messages, patterns): old {len(so)}, new {len(sn)}, identical and in order: {so==sn}")
def docs(tree):
    return [(getattr(n,'name','<module>'),len((ast.get_docstring(n,clean=False) or '').splitlines())) for n in ast.walk(tree) if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and ast.get_docstring(n,clean=False)]
do,dn=docs(ast.parse(old)),docs(ast.parse(new))
print(f"docstrings: old {len(do)} ({sum(l for _,l in do)} lines)  new {len(dn)} ({sum(l for _,l in dn)} lines)")
def comments(src): return [(t.start[0],t.string) for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type==tokenize.COMMENT]
co,cn=comments(old),comments(new)
print(f"comments: old {len(co)}  new {len(cn)}")
KINDS={'noqa':r'#\s*noqa','type: ignore':r'#\s*type:\s*ignore','fmt:':r'#\s*fmt:','pragma':r'#\s*pragma','nosec':r'#\s*nosec','fail-soft':r'#\s*fail-soft','RETIRED-RULE-OK':r'RETIRED-RULE-OK','pylint':r'#\s*pylint','ruff:':r'#\s*ruff:'}
print(f"\n{'comment that a tool or a check reads':36s} old  new")
for k,pat in KINDS.items():
    a=[c for _,c in co if re.search(pat,c)]; b=[c for _,c in cn if re.search(pat,c)]
    print(f"{k:36s} {len(a):3d}  {len(b):3d}"+("   <-- LESS" if len(b)<len(a) else ""))
oldfs=collections.Counter(c.strip() for _,c in co if 'fail-soft' in c); newfs=collections.Counter(c.strip() for _,c in cn if 'fail-soft' in c)
lost=oldfs-newfs; print("\nfail-soft explanations in old but not in new (exact text):", sum(lost.values()))
for k,v in list(lost.items())[:8]: print("   ",v,"x",k[:150])
