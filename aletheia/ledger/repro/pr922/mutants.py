"""#922: break each part of the fair-share ceiling in the merged tree; the PR's two test files must go red for each."""
import pathlib, shutil, subprocess, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr922")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
SL, SS = "divineos/core/system_load_check.py", "divineos/core/suite_slot.py"
sl0 = (ROOT / "merged/src" / SL).read_text(encoding="utf-8"); ss0 = (ROOT / "merged/src" / SS).read_text(encoding="utf-8")
M = [
 ("M0 NO CHANGE (control)", None, None, None),
 ("M1 ceiling never applied (total ignored)", SL, "        workers = min(workers, fair_share)", "        pass"),
 ("M2 ceiling is 100 percent, not 40", SL, "int(total_bytes * FAIR_SHARE_FRACTION)", "int(total_bytes * 1.0)"),
 ("M3 floor of one worker removed (a small machine is refused)", SL, "    return max(1, workers)\n\n\ndef pytest_parallel_flag", "    return workers\n\n\ndef pytest_parallel_flag"),
 ("M4 unknown total no longer means 'no ceiling'", SL, "    if total_bytes:\n        fair_share", "    if True:\n        total_bytes = total_bytes or 0\n        fair_share"),
 ("M5 the suite slot does not pass the total on", SS, "load.flag_for_available(max(0, free - pending), cpus, job_label, total=whole)", "load.flag_for_available(max(0, free - pending), cpus, job_label)"),
 ("M6 the real sizing path does not pass the total on", SL, "job_label, total=int(memory.total)", "job_label"),
 ("M7 the message never says 'fair share'", SL, "    if workers < recommended_workers(available, cpus):", "    if False:"),
 ("M8 the ceiling is applied to the free-memory number instead of the claim", SL, "        fair_share = int(total_bytes * FAIR_SHARE_FRACTION) // WORKER_MEMORY_BYTES\n        workers = min(workers, fair_share)", "        workers = min(workers, int(total_bytes * FAIR_SHARE_FRACTION) // WORKER_MEMORY_BYTES // 2 * 2 if False else workers)"),
]
for name, f, old, new in M:
    d = ROOT / "mut_src"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "merged/src", d, ignore=shutil.ignore_patterns("__pycache__"))
    if f:
        base = sl0 if f == SL else ss0
        if base.count(old) != 1: print(f"{name}: CANNOT APPLY ({base.count(old)}x)"); continue
        (d / f).write_text(base.replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", str(ROOT / "test_suite_slot.py"), str(ROOT / "test_system_load_worker_sizing.py"), "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(ROOT), timeout=900)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:72s} {(summ[-1].strip() if summ else r.stdout[-120:])[:60]}")
