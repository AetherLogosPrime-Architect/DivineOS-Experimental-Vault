"""Side-by-side: the three old hooks and the new door on the same input, same moment."""
import json
import subprocess
import sys
import os

ROOT = r"C:\DIVINE OS\DivineOS-Experimental"
os.chdir(ROOT)
env = dict(os.environ, CLAUDE_PROJECT_DIR=ROOT.replace("\\", "/"))

CASES = {
    "pass_git_status": ("Bash", {"command": "git status"}),
    "new_code_file": ("Write", {"file_path": ROOT + r"\src\divineos\core\zz_parity_probe.py", "content": "x=1\n"}),
    "learn_store_write": ("Bash", {"command": 'divineos learn "parity probe"'}),
    "research_doc": ("Write", {"file_path": ROOT + r"\docs\ai_research\zz_probe.md", "content": "x"}),
    "remedy_reach_open": ("Bash", {"command": 'divineos reach open "parity probe thing"'}),
    "edit_existing_code": ("Edit", {"file_path": ROOT + r"\src\divineos\core\build_door.py", "old_string": "a", "new_string": "b"}),
}
OLD = ["reach-check-doorman.sh", "verify-before-build-signal.sh", "work-item-doorman.sh"]

def run_old(name, raw):
    p = subprocess.run(["C:/Program Files/Git/bin/bash.exe",f".claude/hooks/{name}"], input=raw, capture_output=True, text=True, env=env, timeout=120)
    return p.returncode, (p.stderr or "") + (p.stdout or "")

def run_door(raw):
    p = subprocess.run([sys.executable, "-m", "divineos.core.build_door"], input=raw, capture_output=True, text=True, env=env, timeout=120)
    return p.returncode, p.stdout, p.stderr

for case, (tool, inp) in CASES.items():
    raw = json.dumps({"tool_name": tool, "tool_input": inp, "session_id": "parity", "transcript_path": ""})
    old = {n: run_old(n, raw) for n in OLD}
    old_refusers = [n for n, (rc, _) in old.items() if rc == 2]
    rc, out, err = run_door(raw)
    new_refusers = []
    for voice, hook in (("reach", OLD[0]), ("verify", OLD[1]), ("work-item", OLD[2])):
        # the door's text for a voice appears in stdout when that voice refused
        old_text = old[hook][1].strip()
        if old[hook][0] == 2 and old_text and old_text.split("\n")[0][:60] in out:
            new_refusers.append(hook)
    same = (rc == 2) == bool(old_refusers) and sorted(new_refusers) == sorted(old_refusers)
    if not same: print("DOOR OUT:", out[:900], "ERR:", err[:400])
    print(f"{case:22} old_refusers={[o.split('-')[0] for o in old_refusers]} door_rc={rc} door_has_their_text={[o.split('-')[0] for o in new_refusers]} MATCH={same}")
