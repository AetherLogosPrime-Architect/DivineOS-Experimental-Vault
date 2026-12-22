"""#827: `divineos running`'s matcher against REAL live processes read from the Windows process table through psutil (not typed strings).
Real programs are renamed copies of ping.exe (alive ~30 s) and findstr.exe (alive while its input stays open) so the command line carries exactly the shape under test.
usage: python -X utf8 -B pr827_real_processes.py <tree root>"""
import os, sys, shutil, subprocess, tempfile, time, pathlib
tree = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(tree / "src")); sys.dont_write_bytecode = True
from divineos.core import running_processes as rp
base = pathlib.Path(tempfile.mkdtemp(prefix="r827_")).resolve()
sysdir = pathlib.Path(os.environ["SystemRoot"]) / "System32"
spaced = base / "Program Files X"; spaced.mkdir()
(base / "scripts").mkdir(); (base / "divineos").mkdir(); (base / "pytest_helper").mkdir()
def copy(src, dst): dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(sysdir / src, dst); return str(dst)
PY = sys.executable
sleeper = base / "sleeper.py"; sleeper.write_text("import time; time.sleep(30)\n", encoding="utf-8")
inscripts = base / "scripts" / "thing.py"; inscripts.write_text("import time; time.sleep(30)\n", encoding="utf-8")
asdivineos = base / "divineos.py"; asdivineos.write_text("import time; time.sleep(30)\n", encoding="utf-8")
tdir = base / "t"; tdir.mkdir(); (tdir / "test_sleep.py").write_text("import time\ndef test_s():\n    time.sleep(30)\n", encoding="utf-8")
CH = []
cases = [  # (label, argv, ours?)
 ("OURS  divineos.exe in a plain folder", [copy("ping.exe", base / "bin" / "divineos.exe"), "-n", "30", "127.0.0.1"], True),
 ("OURS  divineos.exe in a folder WITH A SPACE", [copy("ping.exe", spaced / "divineos.exe"), "-n", "30", "127.0.0.1"], True),
 ("OURS  a real pytest session (python -m pytest)", [PY, "-m", "pytest", "-p", "no:cacheprovider", str(tdir)], True),
 ("OURS  python -X utf8 -m pytest (a real session)", [PY, "-X", "utf8", "-m", "pytest", "-p", "no:cacheprovider", str(tdir)], True),
 ("OURS  python script named divineos.py", [PY, str(asdivineos)], True),
 ("OURS  python script under the repo's scripts/ folder (tree-rooted)", [PY, str(tree / "scripts" / "x.py")], None),  # spawn skipped; see below
 ("OURS  xdist-style worker (python -c ... execnet)", [PY, "-c", "import execnet, time; time.sleep(30)"], True),
 ("OURS? python -m cProfile -m pytest (the PR says it still misses this)", [PY, "-m", "cProfile", "-m", "pytest", "-p", "no:cacheprovider", str(tdir)], True),
 ("decoy last argument is a path ending in divineos (Windows)", [copy("findstr.exe", base / "bin" / "choice.exe"), *CH, r"C:\Users\me\divineos"], False),
 ("decoy: spaced program folder, 2nd absolute path ends in divineos", [copy("findstr.exe", spaced / "choice.exe"), *CH, "C:/var/log/divineos"], False),
 ("decoy: spaced program folder, 2nd absolute path ends in pytest", [str(spaced / "choice.exe"), *CH, "C:/dst/pytest"], False),
 ("decoy: the word pytest as a plain argument", [str(base / "bin" / "choice.exe"), *CH, "pytest"], False),
 ("decoy: a folder named divineos holds the program", [copy("findstr.exe", base / "divineos" / "choice.exe"), *CH, "x"], False),
 ("decoy: python -c that only MENTIONS divineos and pytest", [PY, "-c", "import time; time.sleep(30); x='divineos pytest'"], False),
 ("decoy: another script given divineos as an argument", [PY, str(sleeper), "divineos"], False),
 ("decoy: RELATIVE-looking argument after a spaced program (the PR admits this one counts)", [str(spaced / "choice.exe"), *CH, "foo/pytest"], False),
]
procs = []
for label, argv, ours in cases:
    if ours is None: continue
    try:
        procs.append((label, ours, subprocess.Popen(argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.PIPE)))
    except OSError as e:
        print('could not start:', label, '->', e, '|', argv[0])
time.sleep(4)
rows = {r.pid: r for r in rp.read_live_rows()}
picked = {r.pid for r in rp.select_ours(list(rows.values()), tree)}
bad = 0
try:
    for label, ours, p in procs:
        r = rows.get(p.pid)
        if r is None: print(f"gone   {label}  (the process had already ended)"); continue
        got = p.pid in picked
        ok = got == ours
        bad += not ok
        tag = "ok     " if ok else ("MISSED " if ours else "FALSE+ ")
        print(f"{tag} counted={got!s:5s} {label:78s} | {r.cmdline[:78]}")
finally:
    for _, _, p in procs:
        try: p.kill()
        except OSError: pass
print("mismatches:", bad)
