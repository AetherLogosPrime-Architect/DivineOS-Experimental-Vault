"""#768: `room_state.report()` on this Windows machine against main's REAL settings and REAL dads_room_stop.py, with the PATH as the harness might have it.
usage: python -X utf8 -B pr768_room_for_real.py <scratch tree with .claude and src/divineos/core/room_state.py> <main tree with src>"""
import os, sys, shutil, json, pathlib, subprocess
scratch = pathlib.Path(sys.argv[1]).resolve(); main_src = str(pathlib.Path(sys.argv[2]).resolve() / "src")
py = r"C:\Users\aethe\Documents\Aletheia\house_checkout\venv\Scripts\python.exe"
code = ("import sys, json; sys.path.insert(0, %r); sys.path.insert(0, %r); sys.dont_write_bytecode=True\n"
        "import room_state as r, pathlib\n"
        "rep = r.report(pathlib.Path(%r), python=%r, removed_marker=pathlib.Path(%r))\n"
        "print(json.dumps({'which_bash': __import__('shutil').which('bash'), 'report': rep}))\n")
def run(label, path_env, settings_edit=None):
    sc = pathlib.Path(str(scratch) + "_" + label.split()[0]); shutil.rmtree(sc, ignore_errors=True); shutil.copytree(scratch, sc)
    if settings_edit:
        f = sc / ".claude" / "settings.json"; d = json.loads(f.read_text(encoding="utf-8")); settings_edit(d); f.write_text(json.dumps(d), encoding="utf-8")
    env = dict(os.environ, PATH=path_env, DIVINEOS_DB=str(sc / "x.db"), CIRCLE_REMOVED_MARKER=str(sc / "none.json"))
    r = subprocess.run([py, "-X", "utf8", "-B", "-c", code % (str(sc / "src" / "divineos" / "core"), main_src, str(sc), py, str(sc / "none.json"))], capture_output=True, text=True, env=env, timeout=300)
    try: out = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: out = {"which_bash": "?", "report": "CRASH: " + (r.stderr or r.stdout)[-300:]}
    rep = out["report"]
    print(f"{label:60s} bash={out['which_bash']}\n    -> {'STANDING (quiet)' if rep == '' else rep.splitlines()[0] + ' | ' + ' / '.join(l for l in rep.splitlines()[1:4] if l.startswith('- '))[:230]}")
git_bash = r"C:\Program Files\Git\usr\bin"; sysd = r"C:\Windows\System32"
base = os.environ["PATH"]
run("A the PATH as this shell has it", base)
run("B Git's bash first", git_bash + os.pathsep + base)
run("C Windows' own bash.exe (WSL launcher) first", sysd + os.pathsep + base)
def spoof(d):
    for g in d["hooks"]["Stop"]:
        for h in g.get("hooks", []):
            if "dads_room_stop.py" in h.get("command", ""): h["command"] = "true # dads_room_stop.py"
run("D spoof: the command only NAMES the room hook", git_bash + os.pathsep + base, spoof)
def unwire(d):
    for g in d["hooks"]["Stop"]:
        g["hooks"] = [h for h in g.get("hooks", []) if "dads_room_stop.py" not in h.get("command", "")]
run("E unwired: the room's entry removed", git_bash + os.pathsep + base, unwire)
