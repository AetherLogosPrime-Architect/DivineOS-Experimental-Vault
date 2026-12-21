"""#874: break each branch of judge() and the cross-arrival control in the merged tool; the PR's 12 tests must go red for each."""
import pathlib, shutil, subprocess, os, re
ROOT = pathlib.Path(r"C:/Users/aethe/Documents/Aletheia/local_only/pr874")
VENV = r"C:/Users/aethe/Documents/Aletheia/house_checkout/venv/Scripts/python.exe"
F = "workbench/linking_audit_2026-11-23/self_arrival_exam.py"
base = (ROOT / "merged" / F).read_text(encoding="utf-8")
M = [
 ("M0 NO CHANGE (control)", None, None),
 ("M1 a file that cannot be opened is no longer COULD NOT LOOK", '    if not facts["exists"]:\n        return "COULD NOT LOOK"\n', ''),
 ("M2 'passed implies held' dropped (reads passed only inside held)", '    if facts["held"] or facts["passed"]:', '    if facts["held"]:'),
 ("M3 a passed row that lost the cap is called ARRIVED", '        if facts["passed"] and facts["surfaced"]:\n            return "ARRIVED"\n        if facts["passed"]:\n            return "PASSED BUT CUT"\n', '        if facts["passed"]:\n            return "ARRIVED"\n'),
 ("M4 a passed-and-cut row is called INDEXED, NOT SHOWN", '        if facts["passed"]:\n            return "PASSED BUT CUT"\n', ''),
 ("M5 a file with no vector is called NOT INDEXED, not NOT EMBEDDED", '    if facts["collected"]:\n        return "NOT EMBEDDED"\n', ''),
 ("M6 the cross-arrival control finds nothing", "            if other != situation_file:\n                found.append((situation_file, other))", "            if False:\n                found.append((situation_file, other))"),
 ("M7 a file counts as its own cross-arrival", "            if other != situation_file:\n                found.append((situation_file, other))", "            if True:\n                found.append((situation_file, other))"),
 ("M8 only ARRIVED stops being a pass (INDEXED, NOT SHOWN counts as a pass)", '    return word == "ARRIVED"', '    return word in ("ARRIVED", "INDEXED, NOT SHOWN")'),
 ("M9 stem match is a plain substring again (05_x inside 105_x)", '    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(stem)}(?![A-Za-z0-9_])", text) is not None', '    return stem in text'),
]
for name, old, new in M:
    d = ROOT / "mut"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(ROOT / "merged", d, ignore=shutil.ignore_patterns("__pycache__"))
    if old:
        if base.count(old) != 1: print(f"{name}: CANNOT APPLY ({base.count(old)}x)"); continue
        (d / F).write_text(base.replace(old, new), encoding="utf-8")
    env = dict(os.environ); env["PYTHONPATH"] = str(d / "src"); env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([VENV, "-m", "pytest", str(d / "tests/test_the_arrival_exam_names_one_reason_per_file.py"), "-q", "-p", "no:cacheprovider", "--no-header"], capture_output=True, text=True, env=env, cwd=str(d), timeout=600)
    summ = [l for l in r.stdout.splitlines() if re.search(r"\b\d+ (passed|failed)", l)]
    print(f"{name:76s} {(summ[-1].strip() if summ else r.stdout[-120:])[:50]}")
