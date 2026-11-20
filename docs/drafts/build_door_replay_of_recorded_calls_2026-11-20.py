"""Replay REAL recorded tool calls through the three old hooks and the new door, same moment, and compare verdicts.

Aria 2026-11-20 (letter 1099, point 4): a hand-written table is the author picking the cases, so the sample here is
drawn from the session transcript with a fixed seed. To keep the replay from leaving side effects (the work-item voice
records a refusal fact for a refused source edit), only Bash calls and Write/Edit of docs, tests and family paths are
drawn; the voices still all run on every call.

Run: python docs/drafts/build_door_replay_of_recorded_calls_2026-11-20.py <transcript.jsonl> [count] [seed]
"""

import json
import os
import random
import subprocess
import sys

ROOT = r"C:\DIVINE OS\DivineOS-Experimental"
GIT_BASH = "C:/Program Files/Git/bin/bash.exe"
OLD = {
    "reach": "reach-check-doorman.sh",
    "verify": "verify-before-build-signal.sh",
    "work-item": "work-item-doorman.sh",
}
os.chdir(ROOT)
env = dict(os.environ, CLAUDE_PROJECT_DIR=ROOT.replace("\\", "/"))


def recorded_calls(path: str, tail_bytes: int = 24_000_000):
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        fh.seek(max(0, size - tail_bytes))
        lines = fh.read().decode("utf-8", "replace").splitlines()[1:]
    for line in lines:
        if '"tool_use"' not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        content = (rec.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                name, inp = block.get("name"), block.get("input") or {}
                path_ = str(inp.get("file_path", "")).replace("\\", "/")
                if name == "Bash" or (
                    name in ("Write", "Edit")
                    and any(seg in path_ for seg in ("/docs/", "/tests/", "/family/", "/exploration/"))
                ):
                    yield name, inp


def run_old(hook: str, raw: str):
    p = subprocess.run([GIT_BASH, f".claude/hooks/{hook}"], input=raw, capture_output=True, text=True, env=env, timeout=120)
    return p.returncode, (p.stderr or "") + (p.stdout or "")


def run_door(raw: str):
    p = subprocess.run([sys.executable, "-m", "divineos.core.build_door"], input=raw, capture_output=True, text=True, env=env, timeout=120)
    return p.returncode, p.stdout


def main() -> None:
    transcript = sys.argv[1]
    count = int(sys.argv[2]) if len(sys.argv) > 2 else 25
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 20261120
    calls = list(recorded_calls(transcript))
    random.Random(seed).shuffle(calls)
    agree = disagree = 0
    for name, inp in calls[:count]:
        raw = json.dumps({"tool_name": name, "tool_input": inp, "session_id": "replay", "transcript_path": ""})
        old = {v: run_old(h, raw) for v, h in OLD.items()}
        old_refusers = sorted(v for v, (rc, _) in old.items() if rc == 2)
        rc, out = run_door(raw)
        door_refusers = sorted(v for v, (orc, otext) in old.items() if orc == 2 and otext.strip()[:50] in out)
        same = (rc == 2) == bool(old_refusers) and door_refusers == old_refusers
        agree += same
        disagree += not same
        label = (inp.get("command") or inp.get("file_path") or "")[:60].replace("\n", " ")
        print(f"{'OK  ' if same else 'DIFF'} {name:5} old={old_refusers} door_rc={rc} door_has={door_refusers}  {label}")
    print(f"agree={agree} disagree={disagree} of {agree + disagree}")


main()
