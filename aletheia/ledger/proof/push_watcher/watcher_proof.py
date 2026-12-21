"""Proof run for the push watcher (house scripts/push_watcher.py, a saved copy in ./subject/).
Part A: the judging code (pure) is handed hand-built records for every outcome.
Part B: the REAL watcher runs against REAL processes this script starts (and kills: only its own, by pid).
Run: python -X utf8 -I watcher_proof.py [path-to-watcher-script] [B]   (B = also run the live part; slower)
PYTHON for the live part: the review venv (has psutil). Nothing of the house's real homes is touched: every file lives in a scratch folder."""
import sys, os, json, time, shutil, subprocess, pathlib, importlib.util, tempfile
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
SUBJ = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "B" else HERE / "subject" / "push_watcher.py"
LIVE = "B" in sys.argv[1:]
ONLY = set(filter(None, os.environ.get("WP_ONLY", "").split(",")))   # e.g. WP_ONLY=B8,B6 runs just those live cases
def want(*tags): return not ONLY or any(t in ONLY for t in tags)
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
SCRATCH = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/watcher_sandbox")
spec = importlib.util.spec_from_file_location("pw_subject", SUBJ); pw = importlib.util.module_from_spec(spec); spec.loader.exec_module(pw)
results = []
def case(name, ok, seen):
    results.append((name, ok)); print(("PASS  " if ok else "FAIL  ") + name + "\n        saw: " + str(seen).replace("\n", " | ")[:260], flush=True)

# ---------------- Part A: the judge, fed hand-built records ----------------
def W(pid, ppid, k="present", n=0): return {"k": k, "n": n, "t": 100.0 + n, "pid": pid, "ppid": ppid, "name": "python.exe", "worker": True}
def P(pid, ppid, k="present", n=0, name="pytest"): return {"k": k, "n": n, "t": 100.0 + n, "pid": pid, "ppid": ppid, "name": name, "worker": False}
def T(n): return {"k": "tick", "n": n, "t": 100.0 + n}
SUMMARY_TAIL = "FAILED tests/test_x.py::test_a - assert 1 == 2\n1 failed, 2 passed in 3.1s\n"
def a(ev, exit_code, tail, ran=True): return pw.assemble(ev, exit_code, tail, ran)

r = a([W(11, 10), W(12, 10), T(40)], 0, "")
case("A1 a push that passed is PASSED and says nothing", r["outcome"] == "PASSED" and pw.final_line(r) == "", r["outcome"])
r = a([W(11, 10), W(12, 10), W(13, 10), W(11, 10, "ended", 10), T(40)], 1, SUMMARY_TAIL)
case("A2 a worker gone while parent and sibling stay = NAMED, 1 death", r["outcome"] == "NAMED" and len(r["deaths"]) == 1, (r["outcome"], len(r["deaths"])))
r = a([W(11, 10), W(12, 10), {"k": "cfg", "n": 7, "t": 107.0, "before": "bare = false", "after": "bare = true"}, T(40)], 1, SUMMARY_TAIL)
case("A3 the repository config flipping during a push = NAMED", r["outcome"] == "NAMED" and r["config_changes"], r["outcome"])
r = a([W(11, 10), W(12, 10), W(11, 10, "ended", 30), W(12, 10, "ended", 30), T(40)], 1, "collecting ...\n")
case("A4 every worker ends together with no pytest summary = TREE_ENDED_EARLY", r["outcome"] == "TREE_ENDED_EARLY", r["outcome"])
r = a([W(11, 10), W(12, 10), W(11, 10, "ended", 30), W(12, 10, "ended", 30), T(40)], 1, "1 failed, 1 passed in 0.3s\n")
case("A4b the same ending WITH pytest's bare -q summary line is NOT 'tree ended early' (ordinary failure)", r["outcome"] != "TREE_ENDED_EARLY", r["outcome"])
r = a([W(11, 10), W(12, 10), T(40)], 1, SUMMARY_TAIL)
case("A5 ordinary test failure, nothing disturbed = NOT_MINE (tests_failed)", r["outcome"] == "NOT_MINE" and r["family"] == "tests_failed", (r["outcome"], r["family"]))
r = a([W(11, 10), W(12, 10), T(40)], 1, "something odd happened\n")
sent = pw.final_line(r)
case("A6 nothing seen and no known words = NOTHING_SEEN, and it prints what it cannot see", r["outcome"] == "NOTHING_SEEN" and "cannot see" in sent, (r["outcome"], sent[:140]))
r = a([W(11, 10), W(12, 10), T(40)], 1, "FAILED x\nMemoryError\n1 failed in 3s\n")
case("A6b a memory crash outranks the ordinary FAILED line; with nothing seen it says the machine ran out of memory", r["family"] == "infrastructure" and r["infra_kind"] == "ran out of memory" and r["outcome"] == "NOTHING_SEEN", (r["family"], r["infra_kind"], r["outcome"]))
r = a([W(11, 10), W(12, 10), W(11, 10, "ended", 10), T(40)], 1, "FAILED x\nMemoryError\n1 failed in 3s\n")
case("A6c ...and a real death on top of the memory crash is still NAMED", r["outcome"] == "NAMED", r["outcome"])
r = a([], 1, SUMMARY_TAIL)
case("A7 zero looks on a failed push that reached the tests = WATCHER_FAILED (never NOTHING_SEEN)", r["outcome"] == "WATCHER_FAILED", r["outcome"])
r = a([], 1, "", False)
case("A8 zero looks on a push stopped by a check before any test = NOT_MINE (expected: it was over in under a second)", r["outcome"] == "NOT_MINE" and r["family"] == "stopped_before_tests", (r["outcome"], r["family"]))
r = a([W(11, 10), T(40)], 1, "", None)
case("A9 could not read the gate's log at all = COULD_NOT_LOOK (not 'tests did not run')", r["outcome"] == "COULD_NOT_LOOK", r["outcome"])
r = a([W(11, 10), W(12, 10), W(13, 10), P(10, 1), W(11, 10, "ended", 40), W(12, 10, "ended", 40), W(13, 10, "ended", 40), P(10, 1, "ended", 40), T(40)], 1, SUMMARY_TAIL)
case("A10 workers and parent leaving together at a NORMAL end are not deaths", r["outcome"] == "NOT_MINE" and not r["deaths"], (r["outcome"], r["deaths"]))
ev = [W(11, 10), W(12, 10), T(2)] + [W(11, 10, "ended", 3)] + [T(30)]
case("A11 order is by sample number: the death is at sample 3", pw.real_deaths(ev)[0]["sample"] == 3, pw.real_deaths(ev))
case("A12 a python name like python3.12 or pythonw.exe is recognised as a worker's interpreter; ipython is not", pw.is_python_name("python3.12") and pw.is_python_name("pythonw.exe") and not pw.is_python_name("ipython"), "")

r = a([W(11, 10), W(12, 10), T(40)], 1, "collecting ...\n")
case("A13 workers still standing at the end and no summary is NOT 'tree ended early'", r["outcome"] == "NOTHING_SEEN", r["outcome"])

# ---------------- Part B: the real watcher against real processes ----------------
def spawn_tree(d, n_workers):
    parent = d / "parent.py"
    parent.write_text(f'''import subprocess, sys, time, pathlib
d = pathlib.Path(r"{d.as_posix()}")
ws = []
for i in range({n_workers}):
    p = subprocess.Popen([sys.executable, "-c", "import sys,time;exec(eval(sys.stdin.readline()))"], stdin=subprocess.PIPE, text=True)
    p.stdin.write(repr("time.sleep(600)") + "\\n"); p.stdin.flush(); ws.append(p)
(d / "pids.json").write_text(__import__("json").dumps({{"parent": __import__("os").getpid(), "workers": [p.pid for p in ws]}}))
while not (d / "stop").exists(): time.sleep(0.1)
for p in ws:
    try: p.kill()
    except Exception: pass
''', encoding="utf-8")
    proc = subprocess.Popen([VENV, str(parent)], cwd=str(d))
    for _ in range(100):
        if (d / "pids.json").exists(): break
        time.sleep(0.1)
    return proc, json.loads((d / "pids.json").read_text())

def kill_pid(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)

def samples(raw):
    try: return max([json.loads(l).get("n", 0) for l in raw.read_text(encoding="utf-8").splitlines() if l.strip()] or [0])
    except Exception: return 0

def live(name, n_workers, kill_workers, kill_all, exit_code, tail_text, expect, start_watcher=True, wait_after_kill=3.0, stale_log=False):
    d = SCRATCH / name
    if d.exists(): shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    raw = d / "raw-1.jsonl"; out = d / "out"; tail = d / "tail.txt"
    if stale_log: tail.write_text(tail_text, encoding="utf-8"); time.sleep(1.5)   # a log from BEFORE this push began
    t0 = time.time()
    proc, pids = spawn_tree(d, n_workers)
    wproc = None
    if start_watcher:
        wproc = subprocess.Popen([VENV, str(SUBJ), "start", "--parent", str(pids["parent"]), "--raw", str(raw)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t_end = time.time() + 90
        while samples(raw) < 12 and time.time() < t_end: time.sleep(0.5)
    if kill_workers:
        for pid in pids["workers"][:kill_workers]: kill_pid(pid)
    if kill_all:
        for pid in pids["workers"]: kill_pid(pid)
    # wait: enough samples after the kill for the watcher's 'settle' rule, by sample count (the watcher's own clock)
    base = samples(raw)
    t_end = time.time() + 120
    while start_watcher and samples(raw) < base + pw.SETTLE + 3 and time.time() < t_end: time.sleep(0.5)
    (d / "stop").write_text("x")
    try: proc.wait(timeout=30)
    except Exception: kill_pid(proc.pid)
    gone = None
    if wproc is not None:
        try: wproc.wait(timeout=60); gone = True
        except Exception: gone = False; kill_pid(wproc.pid)
    if not stale_log: tail.write_text(tail_text, encoding="utf-8")   # the gate writes its log DURING the push
    fin = subprocess.run([VENV, str(SUBJ), "finish", "--raw", str(raw), "--exit", str(exit_code), "--out-dir", str(out), "--tail-file", str(tail), "--started", str(t0)], capture_output=True, text=True, timeout=60)
    reports = sorted(out.glob("push-*.json")) if out.exists() else []
    rep = json.loads(reports[-1].read_text(encoding="utf-8")) if reports else None
    return rep, fin.stderr.strip(), gone, samples(raw), raw

def mean_gap(raw):
    t = [json.loads(l)["t"] for l in raw.read_text(encoding="utf-8").splitlines() if l.strip() and "t" in json.loads(l)]
    n = samples(raw); return (max(t) - min(t)) / n if n and len(t) > 1 else 0

if LIVE:
    print("\n--- Part B: live ---", flush=True)
    if want("B1"):
        rep, sent, gone, n, raw = live("b1_one_worker_killed", 3, 1, False, 1, SUMMARY_TAIL, "NAMED")
        case("B1 kill ONE of 3 real workers during a run = NAMED, 1 death", rep and rep["outcome"] == "NAMED" and len(rep["deaths"]) == 1, (rep and rep["outcome"], rep and len(rep["deaths"]), f"samples={n}", sent[:110]))
    if want("B2"):
        rep, sent, gone, n, raw = live("b2_all_workers_killed", 3, 0, True, 1, "collecting ...\n", "TREE_ENDED_EARLY")
        case("B2 kill ALL workers with no pytest summary = TREE_ENDED_EARLY", rep and rep["outcome"] == "TREE_ENDED_EARLY", (rep and rep["outcome"], f"samples={n}"))
    if want("B3","B3b"):
        rep, sent, gone, n, raw = live("b3_clean_ordinary_failure", 3, 0, False, 1, SUMMARY_TAIL, "NOT_MINE")
        case("B3 CONTROL: nothing killed, ordinary failure = NOT_MINE / tests_failed (the watcher does not invent a death)", rep and rep["outcome"] == "NOT_MINE" and rep["family"] == "tests_failed" and not rep["deaths"], (rep and rep["outcome"], rep and rep["family"], rep and rep["deaths"], f"samples={n}"))
        gap = mean_gap(raw)
        case("B3b it looked at the machine, and reports how often it ACTUALLY looked (asked: 0.25 s)", rep and rep["samples"] >= 12 and rep["mean_interval_s"] > 0, f"samples={rep and rep['samples']} measured mean interval={rep and rep['mean_interval_s']} s (asked 0.25 s)")
    if want("B4"):
        rep, sent, gone, n, raw = live("b4_nothing_known", 3, 0, False, 1, "something odd happened\n", "NOTHING_SEEN")
        case("B4 nothing killed, unfamiliar failure words = NOTHING_SEEN, and the sentence says what it cannot see", rep and rep["outcome"] == "NOTHING_SEEN" and "cannot see" in sent, (rep and rep["outcome"], sent[:150]))
    if want("B5"):
        rep, sent, gone, n, raw = live("b5_watcher_never_started", 3, 0, False, 1, SUMMARY_TAIL, "WATCHER_FAILED", start_watcher=False)
        case("B5 the watcher never started on a failed push = WATCHER_FAILED, said aloud", rep and rep["outcome"] == "WATCHER_FAILED" and "never got a look" in sent, (rep and rep["outcome"], sent[:120]))
    if want("B8"):
        rep, sent, gone, n, raw = live("b8_stale_log", 3, 0, False, 1, "FAILED x\n1 failed in 1s\n", "NOT_MINE", stale_log=True)
        case("B8 a gate log older than this push is NOT read as this push's words (family = stopped_before_tests)", rep and rep["family"] == "stopped_before_tests", (rep and rep["outcome"], rep and rep["family"]))
    if want("B6","B7"):
        rep, sent, gone, n, raw = live("b6_passed", 3, 0, False, 0, "", "PASSED")
        out = SCRATCH / "b6_passed" / "out"
        case("B6 a passing push writes no report and prints nothing", rep is None and sent == "" and not (out.exists() and any(out.iterdir())), (rep, sent))
        case("B7 the watcher ends by ITSELF when its push is over (no leaked process)", gone is True, f"watcher exited by itself: {gone}")

    if want("B9"):
        d = SCRATCH / "b9_decoy"
        if d.exists(): shutil.rmtree(d, ignore_errors=True)
        (d / "mine").mkdir(parents=True); (d / "other").mkdir(parents=True)
        mine, mp = spawn_tree(d / "mine", 3); other, op = spawn_tree(d / "other", 3)
        raw = d / "raw-1.jsonl"
        wproc = subprocess.Popen([VENV, str(SUBJ), "start", "--parent", str(mp["parent"]), "--raw", str(raw)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t_end = time.time() + 90
        while samples(raw) < 12 and time.time() < t_end: time.sleep(0.5)
        for pid in op["workers"][:2]: kill_pid(pid)                      # ANOTHER push's workers die
        base = samples(raw); t_end = time.time() + 120
        while samples(raw) < base + pw.SETTLE + 3 and time.time() < t_end: time.sleep(0.5)
        (d / "mine" / "stop").write_text("x"); (d / "other" / "stop").write_text("x")
        for q in (mine, other):
            try: q.wait(timeout=30)
            except Exception: kill_pid(q.pid)
        try: wproc.wait(timeout=60)
        except Exception: kill_pid(wproc.pid)
        (d / "tail.txt").write_text(SUMMARY_TAIL, encoding="utf-8")
        subprocess.run([VENV, str(SUBJ), "finish", "--raw", str(raw), "--exit", "1", "--out-dir", str(d / "out"), "--tail-file", str(d / "tail.txt"), "--started", "0"], capture_output=True, text=True, timeout=60)
        rep = json.loads(sorted((d / "out").glob("push-*.json"))[-1].read_text(encoding="utf-8"))
        case("B9 workers of ANOTHER push dying during my push are not my push's deaths", rep["outcome"] == "NOT_MINE" and not rep["deaths"], (rep["outcome"], rep["deaths"], f"samples={rep['samples']}"))

bad = [n for n, ok in results if not ok]
print(f"\n{len(results)-len(bad)} of {len(results)} passed" + ("" if not bad else f"; FAILED: {bad}"))
sys.exit(1 if bad else 0)
