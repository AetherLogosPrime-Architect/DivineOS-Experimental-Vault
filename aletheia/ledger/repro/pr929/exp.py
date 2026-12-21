import os, subprocess, shutil, sys, pathlib, tempfile, textwrap
ROOT=pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/exp929")
BASH=r"C:/Program Files/Git/bin/bash.exe"
VENVS=r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts"
def sh(cmd,cwd,env=None):
    return subprocess.run(cmd,cwd=str(cwd),capture_output=True,text=True,env=env,timeout=300)
def git(repo,*a): 
    r=sh(["git",*a],repo); 
    assert r.returncode in (0,1) or a[0]=="merge", (a,r.stdout,r.stderr); return r
def write(repo,rel,txt):
    p=repo/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(textwrap.dedent(txt).lstrip("\n"),encoding="utf-8",newline="\n")
def commit(repo,msg): git(repo,"add","-A"); r=sh(["git","commit","--no-verify","-q","-m",msg],repo); assert r.returncode==0,r.stderr
def fresh(name):
    d=pathlib.Path(tempfile.mkdtemp(prefix="exp-"+name+"-"))
    sh(["git","init","-q","--initial-branch=main",str(d)],d.parent)
    git(d,"config","user.email","t@t"); git(d,"config","user.name","t"); git(d,"config","core.autocrlf","false")
    return d
def env(extra=None):
    e=dict(os.environ); e["PATH"]=VENVS+os.pathsep+e["PATH"]
    h=tempfile.mkdtemp(prefix="exp-home-"); e["HOME"]=h; e["USERPROFILE"]=h; e["DIVINEOS_HOME"]=h+"/d"
    if extra: e.update(extra)
    return e
def guard(which,repo,extra_env=None,prelude=""):
    script=str(ROOT/("new.sh" if which=="new" else "old.sh"))
    cmd=[BASH,"-c", prelude+f'bash "{script}"']
    r=sh(cmd,repo,env(extra_env)); err=r.stderr
    scope=[l for l in err.splitlines() if l.startswith("[merge-test] scope")]
    run=[l for l in err.splitlines() if "running" in l and "test file" in l]
    verdict=("REFUSED" if r.returncode!=0 else ("passed" if any("pass" in l for l in err.splitlines()) else "exit0-no-test"))
    notes=[l for l in err.splitlines() if "no test names" in l or "nothing to test" in l or "could not" in l]
    return r.returncode,verdict,(scope[0][14:150] if scope else ""),(run[0][13:] if run else ""),notes[:1]
def report(title,repo,**kw):
    print(f"\n== {title}")
    for w in ("old","new"):
        rc,v,scope,run,notes=guard(w,repo,**kw)
        print(f"   {w.upper()} guard: exit {rc} {v:12s} | {run or '(no tests run)'}"+(f" | {notes[0][14:80]}" if notes else ""))
        if w=="new" and scope: print(f"        new scope line: {scope}")
