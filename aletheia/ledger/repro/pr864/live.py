import os, sys, subprocess, shutil, time
H=r"C:/Users/aethe/Documents/Aletheia/local_only/p864/home2"
shutil.rmtree(H,ignore_errors=True); os.makedirs(H)
os.environ.update(DIVINEOS_HOME=H+"/d",USERPROFILE=H,HOME=H)
src,clone,branch=sys.argv[1],sys.argv[2],sys.argv[3]
sys.path.insert(0,src); os.chdir(clone)
from click.testing import CliRunner
from divineos.cli import cli
from divineos.cli.audit_commands import compute_branch_patch_id, resolve_pr_head
from divineos.core.watchmen import store
def sh(*a): return subprocess.run(a,capture_output=True,text=True).stdout.strip()
subprocess.run(["git","fetch","-q","origin",branch],capture_output=True)
tree=sh("git","rev-parse",f"origin/{branch}^{{tree}}"); pid=compute_branch_patch_id(f"origin/{branch}","origin/main")
print("REAL gh, resolve_pr_head('864'):", resolve_pr_head("864"))
print("REAL gh, a merged PR (#775):    ", resolve_pr_head("775")[1][:90] or resolve_pr_head("775"))
print("REAL gh, a PR that does not exist:", resolve_pr_head("99999")[1][:90])
def mkround(anchor):
    rid=store.submit_round(actor="user",focus="live-line scenario for #864")
    store.submit_finding(round_id=rid,actor="user",severity="INFO",category="KNOWLEDGE",title="CONFIRMS: operator scenario",description="Operator scenario confirm.")
    store.submit_finding(round_id=rid,actor="aletheia",severity="INFO",category="KNOWLEDGE",title="CONFIRMS: scenario",description="Scenario confirm. "+anchor)
    return rid
def run(label,rid,*extra):
    cmd=cli.commands["audit"].commands["prepare-merge"]; r=CliRunner().invoke(cmd,[rid,*extra])
    out=[l for l in r.output.splitlines() if l.strip()]
    head=next((l for l in out if l.startswith(("[+]","[!]","Reviewed PR"))),out[0] if out else "")
    handed=any("External-Review" in l for l in out)
    print(f"{label:46s} exit={r.exit_code}  text handed over={handed}\n      {head[:150]}")
good=mkround(f"Tree {tree} patch-id {pid} git-version 2.45.0")
stale=mkround("Tree "+"0"*40+" patch-id "+"1"*40+" git-version 2.45.0")
print()
run("1 anchored to the real head, --pr 864", good,"--pr","864")
run("2 anchor from a version that moved (stale)", stale,"--pr","864")
run("3 --branch that disagrees with GitHub", good,"--pr","864","--branch","main")
run("4 --pr of a merged PR (#775)", good,"--pr","775")
run("5 no --pr, cwd branch has no PR/is detached", good)
