import os, sys, subprocess, tempfile, time, pathlib, shutil
H=r"C:/Users/aethe/Documents/Aletheia/local_only/p864/home"
shutil.rmtree(H,ignore_errors=True); os.makedirs(H)
os.environ.update(DIVINEOS_HOME=H+"/d",USERPROFILE=H,HOME=H)
sys.path.insert(0, sys.argv[1])           # the PR's src
from divineos.cli.audit_commands import anchor_state_for_round, compute_branch_patch_id
from divineos.core.watchmen import store
print("using:", sys.modules['divineos.cli.audit_commands'].__file__)
def git(cwd,*a):
    return subprocess.run(["git","-c","user.name=t","-c","user.email=t@t",*a],cwd=cwd,capture_output=True,text=True,check=True).stdout.strip()
T=pathlib.Path(tempfile.mkdtemp(prefix="p864-"))
o=T/"origin.git"; o.mkdir(); git(o,"init","--bare","-b","main")
w=T/"work"; git(T,"clone",str(o),str(w))
(w/"base.txt").write_text("base\n"); git(w,"add","."); git(w,"commit","-m","base"); git(w,"push","origin","HEAD:main")
git(w,"checkout","-b","feature"); (w/"c.txt").write_text("v1\n"); git(w,"add","."); git(w,"commit","-m","v1"); git(w,"push","origin","feature"); git(w,"fetch","origin")
os.chdir(w)
def anchors():
    return f"Tree {git(w,'rev-parse','origin/feature^{tree}')} patch-id {compute_branch_patch_id('origin/feature','origin/main')} git-version 2.45.0"
rid=store.submit_round(actor="user",focus="p864 scenario")
def confirm(title="CONFIRMS: the change"):
    return store.submit_finding(round_id=rid,actor="aletheia",severity="INFO",category="KNOWLEDGE",title=title,description="Aletheia confirms. "+anchors())
confirm()
print("A  confirm at v1, branch at v1                      ->",anchor_state_for_round(rid,"feature")[0],"   (expected: holds)")
(w/"c.txt").write_text("v2\n"); git(w,"commit","-am","v2"); git(w,"push","origin","feature")
print("B  branch edited to v2, no new confirm              ->",anchor_state_for_round(rid,"feature")[0],"   (expected: stale)")
time.sleep(1.1); confirm("CONFIRMS: the change, v2 (fresh confirm, as the tool tells you to file)")
print("C  FRESH confirm filed at v2, branch at v2          ->",anchor_state_for_round(rid,"feature")[0],"   (expected: holds)")
exts=[f for f in store.list_findings(round_id=rid,limit=200) if f.actor=="aletheia"]
print("   store order, titles:",[f.title[:28] for f in exts],"(code takes the LAST one)")
# D: withdrawal. new round, confirm at current tree, then a withdrawal finding
rid2=store.submit_round(actor="user",focus="p864 withdrawn")
store.submit_finding(round_id=rid2,actor="aletheia",severity="INFO",category="KNOWLEDGE",title="CONFIRMS: the change",description="Aletheia confirms. "+anchors())
time.sleep(1.1)
store.submit_finding(round_id=rid2,actor="aletheia",severity="HIGH",category="KNOWLEDGE",title="WITHDRAWN: I withdraw my confirm; do not merge",description="I withdraw the confirm above. The branch is unchanged but my yes is withdrawn.")
print("D  confirm, then a WITHDRAWN finding, branch unchanged ->",anchor_state_for_round(rid2,"feature")[0],"   (a withdrawn yes should NOT be 'holds')")
rid3=store.submit_round(actor="user",focus="p864 hold")
store.submit_finding(round_id=rid3,actor="aletheia",severity="INFO",category="KNOWLEDGE",title="CONFIRMS: the change",description="Aletheia confirms. "+anchors())
time.sleep(1.1)
store.submit_finding(round_id=rid3,actor="aletheia",severity="HIGH",category="KNOWLEDGE",title="HOLD: a defect found after the confirm",description="HOLD on the same version; I found a defect.")
print("E  confirm, then a HOLD finding, branch unchanged      ->",anchor_state_for_round(rid3,"feature")[0],"   (a later HOLD should NOT be 'holds')")
shutil.rmtree(T,ignore_errors=True)
