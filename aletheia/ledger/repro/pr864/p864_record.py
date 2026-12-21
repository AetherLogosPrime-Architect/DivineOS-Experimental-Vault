import os, sys, subprocess, tempfile, pathlib, shutil
sys.path.insert(0, sys.argv[1])
H=r"C:/Users/aethe/Documents/Aletheia/local_only/p864home7"; shutil.rmtree(H,ignore_errors=True); os.makedirs(H)
os.environ.update(DIVINEOS_HOME=H+"/d",USERPROFILE=H,HOME=H)
from click.testing import CliRunner
from divineos.cli import cli
from divineos.core.watchmen import store
def git(cwd,*a): return subprocess.run(["git","-c","user.name=t","-c","user.email=t@t",*a],cwd=cwd,capture_output=True,text=True,check=True).stdout.strip()
T=pathlib.Path(tempfile.mkdtemp(prefix="rec-")); o=T/"o.git"; o.mkdir(); git(o,"init","--bare","-b","main")
w=T/"w"; git(T,"clone",str(o),str(w)); (w/"b.txt").write_text("b\n"); git(w,"add","."); git(w,"commit","-m","b"); git(w,"push","origin","HEAD:main")
git(w,"checkout","-b","feature"); (w/"m.py").write_text("def f(xs):\n    for x in xs:\n        a(x)\n        b(x)\n"); git(w,"add","."); git(w,"commit","-m","v1"); git(w,"push","origin","feature"); git(w,"fetch","origin"); os.chdir(w)
cmd=cli.commands["audit"].commands["file-external-confirm"]
print("options:", [p.name for p in cmd.params])
rid=store.submit_round(actor="user",focus="record test")
tree=git(w,"rev-parse","origin/feature^{tree}")
r=CliRunner().invoke(cmd,["--round",rid,"--actor","aletheia","--branch","feature","--claimed-tree",tree])
print("exit",r.exit_code); print("\n".join(r.output.splitlines()[:6])[:600])
fs=[f for f in store.list_findings(round_id=rid,limit=20) if f.actor=="aletheia"]
d=fs[0].description if fs else "(no finding)"
print("\nSTORED DESCRIPTION:", d[:400])
print("records the exact id:", "verbatim-patch-id" in d)
