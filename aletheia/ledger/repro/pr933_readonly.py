"""#933: `remove_stale_pytest_runs` on REAL folders: a finished run holding a READ-ONLY file (git marks pack files read-only; Windows refuses to unlink them), a run whose
process is alive, and the newest three. usage: python -X utf8 -B pr933_readonly.py <tree root>"""
import os, sys, stat, time, pathlib, tempfile, subprocess
tree = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(tree / "src")); sys.dont_write_bytecode = True
from divineos.core import body_awareness as ba
pyt = pathlib.Path(tempfile.mkdtemp(prefix="ro933_"))
sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])
def run(name, age, readonly=False):
    d = pyt / name; (d / "sub").mkdir(parents=True); f = d / "sub" / "pack.idx"; f.write_text("x", encoding="utf-8")
    if readonly: os.chmod(f, stat.S_IREAD)
    t = time.time() - age; os.utime(d, (t, t)); return d
newest = [run(f"run-90000{i}", 10 + i) for i in range(3)]
dead_ro = run("run-910000", 4000, readonly=True)        # finished, holds a read-only file
dead_plain = run("run-910001", 5000)
alive = run(f"run-{sleeper.pid}", 7200)                 # an hour+ old but its process is alive
nonum = run("run-oldstyle", 6000)                       # no process number in the name
print("stale list:", sorted(p.name for p in ba.stale_pytest_run_dirs(pyt)))
n = ba.remove_stale_pytest_runs(pyt)
left = sorted(p.name for p in pyt.iterdir())
print(f"removed {n}; left: {left}")
print("read-only file's folder gone:", not dead_ro.exists(), "| plain dead gone:", not dead_plain.exists(), "| live process folder kept:", alive.exists(), "| newest three kept:", all(d.exists() for d in newest), "| no-number folder judged by age (gone):", not nonum.exists())
sleeper.kill()
