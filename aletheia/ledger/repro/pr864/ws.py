import os, sys, subprocess, tempfile, pathlib, shutil
sys.path.insert(0, sys.argv[1])
H=r"C:/Users/aethe/Documents/Aletheia/local_only/p864/home3"; shutil.rmtree(H,ignore_errors=True); os.makedirs(H)
os.environ.update(DIVINEOS_HOME=H+"/d",USERPROFILE=H,HOME=H)
from divineos.cli.audit_commands import anchor_state_for_round, compute_branch_patch_id
from divineos.core.watchmen import store
def git(cwd,*a): return subprocess.run(["git","-c","user.name=t","-c","user.email=t@t",*a],cwd=cwd,capture_output=True,text=True,check=True).stdout.strip()
def scenario(label,path,v1,v2):
    T=pathlib.Path(tempfile.mkdtemp(prefix="ws-")); o=T/"o.git"; o.mkdir(); git(o,"init","--bare","-b","main")
    w=T/"w"; git(T,"clone",str(o),str(w)); (w/"base.txt").write_text("b\n"); git(w,"add","."); git(w,"commit","-m","b"); git(w,"push","origin","HEAD:main")
    git(w,"checkout","-b","feature"); (w/path).write_text(v1); git(w,"add","."); git(w,"commit","-m","v1"); git(w,"push","origin","feature"); git(w,"fetch","origin"); os.chdir(w)
    a=f"Tree {git(w,'rev-parse','origin/feature^{tree}')} patch-id {compute_branch_patch_id('origin/feature','origin/main')} git-version 2.45.0"
    rid=store.submit_round(actor="user",focus=label); store.submit_finding(round_id=rid,actor="aletheia",severity="INFO",category="KNOWLEDGE",title="CONFIRMS: x",description="c. "+a)
    (w/path).write_text(v2); git(w,"commit","-am","v2"); git(w,"push","origin","feature")
    st=anchor_state_for_round(rid,"feature"); same_tree=git(w,"rev-parse","origin/feature^{tree}") in a
    print(f"{label:58s} tree same={same_tree}  ->  {st[0]}")
    os.chdir(H); shutil.rmtree(T,ignore_errors=True)
py1="def run(items):\n    for x in items:\n        prepare(x)\n        commit(x)\n"
py2="def run(items):\n    for x in items:\n        prepare(x)\n    commit(x)\n"
scenario("python: last line moved OUT of the loop (whitespace only)","m.py",py1,py2)
scenario("control: python: a real word changed","m.py",py1,py1.replace("commit","commit_all"))
mk1="all:\n\ttest -f x\n"; mk2="all:\n    test -f x\n"
scenario("Makefile: tab turned into spaces (breaks the recipe)","Makefile",mk1,mk2)
yml1="steps:\n  - run: a\n    if: ok\n"; yml2="steps:\n  - run: a\nif: ok\n"
scenario("yaml: a key moved up a level (whitespace only)","ci.yml",yml1,yml2)
