"""#869 new head 149046e31: the warm-up's lock is now the SYSTEM's (os_file_lock), not a file's age. REAL processes on this real disk.
  python -X utf8 lock_probe.py <merged tree root>
A: a live holder, a second run, a killed holder, a leftover file, and a live holder whose lock FILE is two hours old.
The case the old age rule got wrong in both directions: a slow live run taken over at minute 31 (two warms at once), a dead run keeping every save queued
until the clock said it could."""
import os, pathlib, subprocess, sys, tempfile, time
root = pathlib.Path(sys.argv[1]).resolve(); py = sys.executable
sys.path.insert(0, str(root / "src"))
from divineos.core import memory_saved_warm as msw
tmp = pathlib.Path(tempfile.mkdtemp(prefix="warm869_")); base = tmp / "base"; memory = tmp / "memory"; memory.mkdir(); base.mkdir()
note = memory / "n.md"; note.write_text("# a note\n\nbody\n", encoding="utf-8")
lock = msw._paths(base)["lock"]
HOLD = r'''
import sys, pathlib, time
sys.path.insert(0, sys.argv[1] + "/src")
from divineos.core import memory_saved_warm as msw
def slow_warm():
    print("HOLDING", flush=True); time.sleep(float(sys.argv[3])); return {"computed": 0}
msw.run(base=pathlib.Path(sys.argv[2]), warm=slow_warm, have_vectors=lambda: set())
print("RUN ENDED", flush=True)
'''
def hold(seconds):
    p = subprocess.Popen([py, "-X", "utf8", "-c", HOLD, str(root), str(base), str(seconds)], stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == "HOLDING"; return p
def ask():
    calls = []
    r = msw.on_write(note, directory=memory, base=base, spawn=lambda b: calls.append(1)); return r, len(calls)
def wait_started(limit=6.0):
    t0 = time.time()
    while time.time() - t0 < limit:
        r, n = ask()
        if r == "started": return r, time.time() - t0
        time.sleep(0.1)
    return r, time.time() - t0

res = []
def case(name, ok, seen): res.append(ok); print(("PASS  " if ok else "FAIL  ") + name + "\n        saw: " + str(seen)[:230], flush=True)

h = hold(25)
r, n = ask(); case("1 while a real run holds the lock, a save is QUEUED and nothing is spawned", r == "queued" and n == 0, (r, n))
pend = msw._paths(base)["pending"]; case("   ...and the pending flag is set", pend.exists(), pend.exists())
pend.unlink(missing_ok=True)
second = subprocess.run([py, "-X", "utf8", "-c", HOLD.replace("print(\"HOLDING\", flush=True); time.sleep(float(sys.argv[3]))", "time.sleep(0)"), str(root), str(base), "0"], capture_output=True, text=True, timeout=60)
case("2 a SECOND run started while the first holds does not run on top; it leaves the pending flag and returns", "RUN ENDED" in second.stdout and pend.exists(), (second.stdout.strip(), pend.exists()))
# 5 a live holder whose lock FILE is two hours old is still live (the old rule would have taken it over)
old = time.time() - 2 * 3600
try:
    os.utime(lock, (old, old)); aged = True
except OSError as e:
    aged = False; print("   (could not age the file while held:", e, ")")
r, n = ask(); case("3 a live holder whose lock file is TWO HOURS old is still live: the save is queued, no second warm", r == "queued" and n == 0, (r, n, "file aged" if aged else "file NOT aged"))
subprocess.run(["taskkill", "/F", "/PID", str(h.pid)], capture_output=True); h.wait()
r, secs = wait_started()
case("4 after the holder is KILLED mid-run, the next save starts a run within seconds (the old rule kept it queued 30 minutes)", r == "started", (r, f"{secs:.2f}s"))
# 5 a leftover lock file nobody holds, however old
lock.write_text("leftover", encoding="utf-8"); os.utime(lock, (old, old))
r, n = ask(); case("5 a leftover lock file nobody holds, two hours old, is free: a run starts", r == "started" and n == 1, (r, n))
# 6 a leftover file that is fresh (a second old) and nobody holds it
lock.write_text("x", encoding="utf-8")
r, n = ask(); case("6 a leftover lock file nobody holds, one second old, is free too (age decides nothing)", r == "started" and n == 1, (r, n))
print(f"\n{sum(res)} of {len(res)} passed")
