import re, pathlib, difflib, subprocess
D=pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/p850")
old=(D/'old_gate.py').read_text(encoding='utf-8').splitlines(); new=(D/'new_gate.py').read_text(encoding='utf-8').splitlines()
sm=difflib.SequenceMatcher(None,old,new,autojunk=False)
removed=[]
for tag,i1,i2,j1,j2 in sm.get_opcodes():
    if tag in('delete','replace'): removed+=old[i1:i2]
print("lines present in old but not in new (difflib):",len(removed))
# 1) the archive: how much of the removed text does it actually contain?
arch=pathlib.Path(r"C:/DIVINE OS/DivineOS-Experimental/docs/archives/code_notes/pre_tool_use_gate_notes_2026-11-06.md")
if arch.exists():
    at=arch.read_text(encoding='utf-8'); norm=lambda s:re.sub(r'\s+',' ',s.strip().lstrip('#').strip())
    aset=norm(at)
    sub=[l for l in removed if len(norm(l))>=25]
    found=sum(1 for l in sub if norm(l) in aset)
    print(f"archive in his working copy: {len(at.splitlines())} lines. Of {len(sub)} substantial removed lines, {found} appear in it ({100*found/len(sub):.1f}%)")
    miss=[l for l in sub if norm(l) not in aset]
    for l in miss[:6]: print("   NOT in archive:",l.strip()[:140])
else: print("archive not found in his working copy")
# 2) specific things the removed notes NAMED: backticked spans and quoted command shapes
removed_text="\n".join(removed)
spans=set(re.findall(r'`([^`\n]{4,80})`',removed_text))
spans|={m for m in re.findall(r"'([^'\n]{6,60})'",removed_text) if re.search(r'[\s/\\$|;&()<>-]',m)}
corpus=(D/'new_gate.py').read_text(encoding='utf-8')
tests=subprocess.run(["git","-C",r"C:/Users/aethe/Documents/Aletheia/house_checkout/main","grep","-h","-I","-e",".","origin/main","--","tests","docs/foundational_truths.md"],capture_output=True,text=True,encoding='utf-8',errors='replace').stdout
corpus+="\n"+tests
absent=sorted(s for s in spans if s not in corpus)
print(f"\nspecific shapes the removed notes named: {len(spans)}; absent from the new file AND from every test and the foundational truths: {len(absent)}")
for s in absent[:25]: print("   ",repr(s)[:110])
