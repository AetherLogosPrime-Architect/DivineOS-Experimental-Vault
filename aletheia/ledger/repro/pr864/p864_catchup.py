import os, sys, subprocess, tempfile, pathlib, shutil
sys.path.insert(0, sys.argv[1])
H=r"C:/Users/aethe/Documents/Aletheia/local_only/p864home4"; shutil.rmtree(H,ignore_errors=True); os.makedirs(H)
os.environ.update(DIVINEOS_HOME=H+"/d",USERPROFILE=H,HOME=H)
from divineos.cli.audit_commands import anchor_state_for_round, compute_branch_patch_id
from divineos.core.watchmen import store
def git(cwd,*a): return subprocess.run(["git","-c","user.name=t","-c","user.email=t@t",*a],cwd=cwd,capture_output=True,text=True,check=True).stdout.strip()
def case(label, main_edit, branch_files, catch_up=True):
    T=pathlib.Path(tempfile.mkdtemp(prefix="cu-")); o=T/"o.git"; o.mkdir(); git(o,"init","--bare","-b","main")
    w=T/"w"; git(T,"clone",str(o),str(w))
    for n,t in branch_files["base"].items(): (w/n).write_text(t)
    git(w,"add","."); git(w,"commit","-m","base"); git(w,"push","origin","HEAD:main")
    git(w,"checkout","-b","feature")
    for n,t in branch_files["change"].items(): (w/n).write_text(t)
    git(w,"commit","-am","the change"); git(w,"push","origin","feature"); git(w,"fetch","origin"); os.chdir(w)
    st=compute_branch_patch_id("origin/feature","origin/main"); vb=compute_branch_patch_id("origin/feature","origin/main",verbatim=True)
    a=f"Tree {git(w,'rev-parse','origin/feature^{tree}')} patch-id {st} / verbatim-patch-id {vb} (git-version 2.43.0)"
    rid=store.submit_round(actor="user",focus=label); store.submit_finding(round_id=rid,actor="aletheia",severity="INFO",category="KNOWLEDGE",title="CONFIRMS: x",description="c. "+a)
    # main moves (someone else's work), then the branch catches up by merging main
    git(w,"checkout","-q","main"); 
    for n,t in main_edit.items(): (w/n).write_text(t)
    git(w,"add","-A"); git(w,"commit","-m","main moves"); git(w,"push","origin","main")
    git(w,"checkout","-q","feature"); git(w,"merge","-q","--no-edit","main"); git(w,"push","origin","feature"); git(w,"fetch","origin")
    st2=compute_branch_patch_id("origin/feature","origin/main"); vb2=compute_branch_patch_id("origin/feature","origin/main",verbatim=True)
    res=anchor_state_for_round(rid,"feature")
    print(f"{label:62s} stable same={st==st2} exact same={vb==vb2}  ->  {res[0]}")
    os.chdir(H); shutil.rmtree(T,ignore_errors=True)
base="\n".join(f"line {i}" for i in range(1,21))+"\n"
chg=base.replace("line 10","line 10\nADDED BY THE REVIEWED CHANGE")
case("catch-up: main edits a DIFFERENT file", {"other.txt":"x\n"}, {"base":{"f.txt":base},"change":{"f.txt":chg}})
case("catch-up: main edits the SAME file, far from the change", {"f.txt":base.replace("line 2\n","line 2 edited by main\n")}, {"base":{"f.txt":base},"change":{"f.txt":chg}})
case("catch-up: main edits a line 3 BELOW the change (inside its context)", {"f.txt":base.replace("line 13\n","line 13 edited by main\n")}, {"base":{"f.txt":base},"change":{"f.txt":chg}})
case("catch-up: main edits a line 3 ABOVE the change (inside its context)", {"f.txt":base.replace("line 8\n","line 8 edited by main\n")}, {"base":{"f.txt":base},"change":{"f.txt":chg}})
