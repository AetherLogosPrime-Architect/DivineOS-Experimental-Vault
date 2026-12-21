import subprocess, re, random
def g(*a):
    return subprocess.run(["git",*a],capture_output=True,text=True,encoding="utf-8",errors="replace").stdout
names=[l.strip() for l in open(r"C:/Users/aethe/Documents/Aletheia/local_only/moved_names_892.txt",encoding="utf-8") if l.strip()]
codeish=re.compile(r"^(src/|scripts/|tests/|\.claude/|\.github/)")
fail=[]; rows=[]
for n in names:
    path=f"docs/drafts/{n}"
    shas=g("log","--diff-filter=A","--format=%H","origin/main","--",path).split()
    if not shas: fail.append((n,"no add commit found")); continue
    first=shas[-1]
    files=g("show","--name-only","--format=",first).split()
    code=[f for f in files if codeish.match(f)]
    rows.append((n,first[:9],len(files),len(code)))
    if not code: fail.append((n,f"introducing commit {first[:9]} changed no code ({len(files)} files)"))
print(f"his rule 'the commit that introduced it also changed code': {len(names)-len(fail)} of {len(names)} pass; failures: {len(fail)}")
for n,w in fail[:15]: print("   ",n[:70],"|",w)
# bulk commits: the introducing commit touched many files (a batch commit can pass this test by luck)
big=[(n,s,tf,c) for n,s,tf,c in rows if tf>40]
print(f"\nintroducing commits that touched MORE THAN 40 files (a batch: code in the same commit may be unrelated): {len(big)} drafts")
# locate drafts that say work is still open (text only helps me LOCATE; I read them)
pat=re.compile(r"(not (yet )?built|still owed|is owed|owed:|not done|todo|to do:|open question|proposal|not implemented|unbuilt|next change|separate change)",re.I)
loc=[]
for n in names:
    t=g("show",f"origin/main:docs/drafts/{n}")
    m=pat.findall(t)
    if m: loc.append((len(m),n))
loc.sort(reverse=True)
print(f"\ndrafts whose own text contains an 'owed / not built / proposal / next change' phrase (to LOCATE, then read): {len(loc)} of {len(names)}")
for c,n in loc[:12]: print(f"   {c:2d}x {n[:100]}")
