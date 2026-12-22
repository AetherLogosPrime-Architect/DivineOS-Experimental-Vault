"""#933: a test session's start-up tidy-up must not delete the run folder of a session still running. REAL processes, REAL pytest sessions.
usage: python -X utf8 -B pr933_sessions.py <tree root> [label]
A sleeping process P owns `tmp/pytest/run-<P's pid>` with an HOUR-OLD modified time. Then 4 real pytest sessions start in the same tree, one after another;
each one's start-up deletes older run folders beyond the 3 newest. P's folder must survive (with the fix) / is deleted (without)."""
import os, sys, time, pathlib, subprocess
tree = pathlib.Path(sys.argv[1]).resolve(); label = sys.argv[2] if len(sys.argv) > 2 else tree.name
py = sys.executable; pyt = tree / "tmp" / "pytest"; pyt.mkdir(parents=True, exist_ok=True)
for d in pyt.glob("run-*"):
    import shutil; shutil.rmtree(d, ignore_errors=True)
sleeper = subprocess.Popen([py, "-c", "import time; time.sleep(600)"])
mine = pyt / f"run-{sleeper.pid}"; mine.mkdir(); old = time.time() - 3600; os.utime(mine, (old, old))
dead = []
for i, age in enumerate((600, 1200, 1800)):    # three finished-looking runs, all NEWER than the sleeper's folder by modified time
    d = pyt / f"run-99999{i}"; d.mkdir(); t = time.time() - age; os.utime(d, (t, t)); dead.append(d)
env = dict(os.environ); env["PYTHONPATH"] = str(tree / "src"); env["PYTHONDONTWRITEBYTECODE"] = "1"
test = "tests/test_check_tests_pin.py"
codes = []
for k in range(4):
    r = subprocess.run([py, "-m", "pytest", test, "-q", "-p", "no:cacheprovider", "--no-header"], cwd=str(tree), env=env, capture_output=True, text=True, timeout=600)
    codes.append(r.returncode)
alive = sleeper.poll() is None
print(f"[{label}] 4 real sessions started (exit codes {codes}); the sleeping process is still alive: {alive}; its run folder still exists: {mine.exists()}")
print(f"[{label}] the other old folders left: {sorted(d.name for d in pyt.glob('run-*') if d.name.startswith('run-99999'))}")
sleeper.kill()
