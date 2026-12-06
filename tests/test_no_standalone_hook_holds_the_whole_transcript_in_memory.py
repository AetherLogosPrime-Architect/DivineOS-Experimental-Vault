"""No registered shell hook holds a whole transcript in memory (Dad 2026-12-05: his computer froze).

The class, not the instance. On 2026-09-24 the same fault was fixed for four Python helpers and a test was proposed:
"a surface that parses the whole file to find the last message fails the test, including one added next month". That
test covered the router's surfaces. Two standalone shell hooks, `retrieval-tally-check.sh` and
`lepos-channel-reflect.sh`, were outside it and read an 874 MB transcript whole, each, at the end of every reply (killed
at a 5 GB cap within 1.5 seconds when measured).

This runs every shell hook registered in settings.json that is handed a transcript path, one at a time, against a big
synthetic transcript with non-ASCII text, in a temporary home, and fails any whose process tree grows past a ceiling no
bounded reader needs. It judges by behaviour (memory used), never by what the script's words say. The words are used
only to PICK which scripts to run, so a hook that reads a big file under another name is not covered: said plainly.
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import psutil
import pytest

from tests._bash_resolver import bash_executable

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / ".claude" / "hooks"
BASH = bash_executable()
TRANSCRIPT_MB = 100
# The invariant is that memory does not GROW with the transcript (Dijkstra, walk-ca27d2cdde9e), not that it is small:
# a hook may legitimately load a model, which costs the same on a tiny file as on a huge one. So each hook runs on a
# small and on a big transcript and the difference must stay under this. A whole read of the big one adds 400 MB and up.
GROWTH_CEILING_MB = 150


def _registered_scripts():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text(encoding="utf-8"))
    found = {}
    for event, groups in settings.get("hooks", {}).items():
        for group in groups:
            for hook in group.get("hooks", []):
                command = hook.get("command", "")
                for token in command.replace('"', " ").split():
                    if token.endswith((".sh", ".py")) and "/hooks/" in token.replace("\\", "/"):
                        found[Path(token).name] = event
    return found


def _takes_a_transcript(script: Path) -> bool:
    return script.is_file() and "transcript_path" in script.read_text(
        encoding="utf-8", errors="replace"
    )


def _scripts_to_check():
    return sorted(name for name in _registered_scripts() if _takes_a_transcript(HOOKS / name))


@pytest.fixture(scope="module")
def big_transcript(tmp_path_factory):
    path = tmp_path_factory.mktemp("bigtranscript") / "t.jsonl"
    old = json.dumps(
        {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": "old — " + "é" * 400}]},
        }
    )
    with open(path, "w", encoding="utf-8") as fh:
        for _ in range(TRANSCRIPT_MB * 1024 * 1024 // (len(old) + 1)):
            fh.write(old + "\n")
        user = {"type": "user", "message": {"role": "user", "content": "the last thing he said"}}
        fh.write(json.dumps(user) + "\n")
        reply = {
            "type": "assistant",
            "message": {"content": [{"type": "text", "text": "the last reply"}]},
        }
        fh.write(json.dumps(reply) + "\n")
    return path


@pytest.fixture(scope="module")
def small_transcript(tmp_path_factory):
    path = tmp_path_factory.mktemp("smalltranscript") / "t.jsonl"
    user = {"type": "user", "message": {"role": "user", "content": "the last thing he said"}}
    reply = {
        "type": "assistant",
        "message": {"content": [{"type": "text", "text": "the last reply"}]},
    }
    path.write_text(json.dumps(user) + "\n" + json.dumps(reply) + "\n", encoding="utf-8")
    return path


def _growth_mb(script: Path, small: Path, big: Path, home: Path) -> float:
    # The big file is run twice and the SECOND run is measured. A hook that keeps a bookmark of where it last read
    # (promise-reach-detector) reads a brand-new session whole exactly once, which is a small file in real use, so
    # measuring that first run would call a steady state hook a leak (Aria ran this on her seat, 2026-12-05, and
    # the real hook peaks at 0.07 GB once it has a bookmark). The first run here makes the bookmark.
    _peak_mb(script, big, home)
    on_big = _peak_mb(script, big, home)
    if on_big < GROWTH_CEILING_MB:
        return on_big  # the whole process was under the growth ceiling, so it cannot have grown past it
    return on_big - _peak_mb(script, small, home)


def _peak_mb(script: Path, transcript: Path, home: Path) -> float:
    env = dict(os.environ)
    env.update(
        CLAUDE_PROJECT_DIR=str(ROOT),
        PYTHONPATH=str(ROOT / "src"),
        HOME=str(home),
        USERPROFILE=str(home),
        DIVINEOS_HOME=str(home / ".divineos"),
    )
    payload = json.dumps(
        {"transcript_path": str(transcript), "hook_event_name": "Stop", "session_id": "t"}
    )
    runner = [sys.executable, str(script)] if script.suffix == ".py" else [BASH, str(script)]
    proc = subprocess.Popen(
        runner,
        cwd=ROOT,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    try:
        proc.stdin.write(payload)
        proc.stdin.close()
    except OSError:
        pass
    parent = psutil.Process(proc.pid)
    peak = 0
    start = time.time()
    while proc.poll() is None and time.time() - start < 120:
        tree = [parent]
        try:
            tree = [parent] + parent.children(recursive=True)
            peak = max(peak, sum(p.memory_info().rss for p in tree if p.is_running()))
        except psutil.Error:
            pass
        if peak > 3 * 1024**3:  # already the failure; stop it before it hurts the machine
            for p in tree:
                try:
                    p.kill()
                except psutil.Error:
                    pass
            break
        time.sleep(0.05)
    if proc.poll() is None:
        proc.kill()
    return peak / 1024**2


@pytest.mark.timeout(300)
def test_the_probe_can_see_a_hook_that_reads_the_whole_file(
    big_transcript, small_transcript, tmp_path
):
    """The control: a script that does the old whole read must show the growth, or a pass below means nothing."""
    greedy = tmp_path / "greedy.sh"
    py = Path(sys.executable).as_posix()
    # the greedy script reads whichever transcript it is handed, through the payload's own path
    greedy.write_text(
        "#!/bin/bash\n"
        'P="$(cat | "'
        + py
        + '" -c "import sys,json;print(json.load(sys.stdin)[\'transcript_path\'])")"\n'
        f'"{py}" -c "import sys;n=len(open(sys.argv[1],encoding=\'utf-8\').read().splitlines());print(n)" "$P"\n',
        encoding="utf-8",
    )
    growth = _growth_mb(greedy, small_transcript, big_transcript, tmp_path)
    assert growth > GROWTH_CEILING_MB, (
        f"the control grew only {growth:.0f} MB, so a pass below means nothing"
    )


@pytest.mark.timeout(300)
@pytest.mark.parametrize("name", _scripts_to_check())
def test_a_registered_hook_that_takes_a_transcript_does_not_grow_with_it(
    name, big_transcript, small_transcript, tmp_path
):
    growth = _growth_mb(HOOKS / name, small_transcript, big_transcript, tmp_path)
    assert growth < GROWTH_CEILING_MB, (
        f"{name} used {growth:.0f} MB more on a {TRANSCRIPT_MB} MB transcript than on a tiny one: it holds the "
        "file in memory. Read only the end (divineos.core.operating_loop.transcript_tail.tail_lines)."
    )
