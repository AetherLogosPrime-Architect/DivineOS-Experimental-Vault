"""#867 (Aether's): 'two seats, one file'. The PR proves the lock with two THREADS in one process and says the two-process case is
the operating system's. This runs REAL separate processes on this real disk.

  python -X utf8 race_probe.py <merged tree root> [--no-lock]

Parent: makes a scratch folder; starts WORKERS real worker processes at once; each keeps out N distinct fingerprints through the
real door.keep_out (and a third kind also returns some). Then reads the list back: every kept fingerprint must be there, none lost,
file valid JSON. --no-lock replaces the door's lock with a no-op (the CONTROL: the probe must then LOSE entries, or it sees nothing).
Then the dead-holder test: a process takes the lock and is KILLED (taskkill /F) while holding it; another must get the lock soon.
"""
import json, os, pathlib, subprocess, sys, tempfile, time

root = pathlib.Path(sys.argv[1]).resolve()
NOLOCK = "--no-lock" in sys.argv
WORKERS, N = 4, 60

WORKER = r'''
import sys, pathlib, contextlib
sys.path.insert(0, sys.argv[1] + "/src")
from divineos.core import his_words_door as door
if sys.argv[5] == "nolock":
    @contextlib.contextmanager
    def _nolock(path):
        yield
    door._locked = _nolock
path = pathlib.Path(sys.argv[2]); w = int(sys.argv[3]); n = int(sys.argv[4])
busy = 0
for i in range(n):
    fp = "%02x%014x" % (w, i)
    for attempt in range(20):
        try:
            door.keep_out(fp=fp, why="a described line number %d from worker %d" % (i, w), by="probe", on="2026-12-21", path=path, index_dir=path.parent / "noindex")
            break
        except door.KeptOutBusy:
            busy += 1
print("worker", w, "busy retries", busy)
'''

tmp = pathlib.Path(tempfile.mkdtemp(prefix="race867_")); lst = tmp / "his_kept_out.json"
py = sys.executable
t0 = time.time()
procs = [subprocess.Popen([py, "-X", "utf8", "-c", WORKER, str(root), str(lst), str(w), str(N), "nolock" if NOLOCK else "lock"],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for w in range(WORKERS)]
outs = [p.communicate(timeout=600) for p in procs]
elapsed = time.time() - t0
for (o, e), p in zip(outs, procs):
    print(o.strip() or "(no output)", "| exit", p.returncode, ("| ERR " + e.strip().splitlines()[-1][:160]) if e.strip() else "")
try:
    data = json.loads(lst.read_text(encoding="utf-8")); got = {e["fp"] for e in data["entries"]}; valid = True
except Exception as exc:
    got, valid = set(), False; print("LIST UNREADABLE:", exc)
want = {"%02x%014x" % (w, i) for w in range(WORKERS) for i in range(N)}
print(f"{'NO-LOCK CONTROL' if NOLOCK else 'WITH LOCK'}: wanted {len(want)} entries, found {len(got & want)}, lost {len(want - got)}, valid json {valid}, {elapsed:.1f}s")

if not NOLOCK:
    HOLD = r'''
import sys, pathlib, time
sys.path.insert(0, sys.argv[1] + "/src")
from divineos.core import os_file_lock
with os_file_lock.held(pathlib.Path(sys.argv[2]), 5.0):
    print("HOLDING", flush=True); time.sleep(120)
'''
    lockfile = tmp / "dead.lock"
    h = subprocess.Popen([py, "-X", "utf8", "-c", HOLD, str(root), str(lockfile)], stdout=subprocess.PIPE, text=True)
    assert h.stdout.readline().strip() == "HOLDING"
    # while held, a second process must be told it is busy, not get the lock
    probe = f"import sys;sys.path.insert(0,{str(root/'src')!r});from divineos.core import os_file_lock;import pathlib;\ntry:\n    with os_file_lock.held(pathlib.Path({str(lockfile)!r}),0.3): print('GOT IT')\nexcept os_file_lock.LockBusy: print('BUSY')"
    print("while the holder lives, another process:", subprocess.run([py, "-c", probe], capture_output=True, text=True).stdout.strip())
    subprocess.run(["taskkill", "/F", "/PID", str(h.pid)], capture_output=True)
    h.wait(); t1 = time.time()
    probe2 = probe.replace("0.3", "5.0")
    print("after the holder is KILLED mid-hold, another process:", subprocess.run([py, "-c", probe2], capture_output=True, text=True).stdout.strip(), f"in {time.time()-t1:.2f}s")
