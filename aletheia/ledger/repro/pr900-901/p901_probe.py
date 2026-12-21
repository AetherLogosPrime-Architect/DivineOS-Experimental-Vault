import sys, os, subprocess, tempfile, pathlib, time
sys.path.insert(0, sys.argv[1])
from divineos.cli import build_flow_commands as bf
from divineos.core.council_walk import Coverage
from divineos.core.council_required import push_choke
def git(cwd,*a,when=None):
    env=dict(os.environ)
    if when: env.update(GIT_AUTHOR_DATE=f"@{when} +0000",GIT_COMMITTER_DATE=f"@{when} +0000")
    return subprocess.run(["git","-c","user.name=t","-c","user.email=t@t",*a],cwd=cwd,capture_output=True,text=True,check=True,env=env).stdout.strip()
T=pathlib.Path(tempfile.mkdtemp(prefix="p901-")); o=T/"o.git"; o.mkdir(); git(o,"init","--bare","-b","main")
A=T/"author"; git(T,"clone",str(o),str(A)); (A/"b.txt").write_text("b\n"); git(A,"add","."); git(A,"commit","-m","b",when=1000); git(A,"push","origin","HEAD:main")
git(A,"checkout","-b","feature"); (A/"f.txt").write_text("v1\n"); git(A,"add","."); git(A,"commit","-m","v1",when=2000); git(A,"push","origin","feature")
S=T/"seat"; git(T,"clone",str(o),str(S))                      # the board's checkout; has origin/feature at v1
git(S,"checkout","-q","-b","feature","origin/feature")          # a LOCAL copy, now going to be stale
(A/"f.txt").write_text("v2\n"); git(A,"commit","-am","v2",when=9000); git(A,"push","origin","feature")
v2=git(A,"rev-parse","HEAD"); ident_author=push_choke.diff_identity(A,base="origin/main",head="feature") if False else None
os.chdir(S)
bf_run=bf._run_git
cov_time=lambda t: Coverage("covered",walk_id="w",lenses=8,closed_at=t)
def r(label,val): print(f"{label:78s} -> {val}")
print("GitHub's head = v2 (committed t=9000); the seat's local 'feature' is stale at v1 (t=2000); the walk closed at t=5000 (so: stale walk, answer should be False)\n")
r("A  head=v2 given (the PR's way): walk postdates build?   [want False]", bf._walk_postdates_build("feature",cov_time(5000),head=v2))
r("B  head=None, bare name (the OLD way / fallback): same?   [stale copy reads v1: says True]", bf._walk_postdates_build("feature",cov_time(5000),head=None))
git(S,"branch","-q","-D","feature") if False else None
git(S,"checkout","-q","--detach","origin/main"); git(S,"branch","-q","-D","feature")
r("C  no local branch, bare name: could not look?              [want None]", bf._walk_postdates_build("feature",cov_time(5000),head=None))
git(S,"fetch","-q","origin","feature")
r("D  no local branch, head given and already fetched          [want False]", bf._walk_postdates_build("feature",cov_time(5000),head=v2))
r("E  an unknown head id, cannot be fetched                    [want None]", bf._walk_postdates_build("feature",cov_time(5000),head="0123456789abcdef0123456789abcdef01234567"))
# bound-diff path: walk bound to the diff identity of v2, computed the way a stamp would (by a ref in the author's clone)
bound=push_choke.diff_identity(A,base="origin/main",head="HEAD")
r("F  walk BOUND to v2's diff; head=v2 sha given in the seat      [want True]", bf._walk_postdates_build("feature",Coverage("covered",walk_id="w",lenses=8,closed_at=1,bound_diff=bound),head=v2))
(A/"f.txt").write_text("v3\n"); git(A,"commit","-am","v3",when=9500); git(A,"push","origin","feature"); v3=git(A,"rev-parse","HEAD")
r("G  same walk, but GitHub's head is now v3 (moved)            [want False]", bf._walk_postdates_build("feature",Coverage("covered",walk_id="w",lenses=8,closed_at=1,bound_diff=bound),head=v3))
