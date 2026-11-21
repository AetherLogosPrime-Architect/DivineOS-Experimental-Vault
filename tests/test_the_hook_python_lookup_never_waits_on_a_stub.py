"""A hook's python lookup must never wait on an interpreter that does not answer.

WHY THIS EXISTS (2026-11-20, Aria, Dad: "go look and see" about Aether's hook timeouts). Aether's checkout had an EMPTY
`.venv` (last written 2026-10-24), so every hook fell from pass 1 of `find_divineos_python` into pass 2, whose first
candidate is `command -v python3`, which on this machine is the Microsoft Store stub at
`.../AppData/Local/Microsoft/WindowsApps/python3`. After the Windows update on the night of 2026-11-19 that stub no
longer exits at once with "Python was not found": a trivial `python3 -c "print(1)"` through it had not returned after
120 s, and the validation inside `find_divineos_python` has no time limit. So each hook waited until the harness killed
it, left the stub process behind (20 alive at once at 14:43), and the next action started thirty more. Six freezes of 100
to 286 s in one seat, none in the seat that has a working `.venv`, in the same minutes.

Draft: docs/drafts/the_hook_python_lookup_never_waits_on_a_stub_draft_2026-11-20.md (walk-c5ec3df963f2).

WHAT IS PINNED, through the real `_lib.sh`, in a throwaway checkout, with a fake candidate that sleeps:
  * the control is alive: the fake really does hang when run directly (a lookup that is merely fast proves nothing);
  * a hanging `python3` under a WindowsApps folder is never even started, and the lookup says so;
  * ANY other hanging candidate is given a short limit and then passed over, so the next candidate wins;
  * two hanging candidates in a row still finish well under the ten second harness limit most hooks have;
  * the real interpreter behind them is still found, so the fix does not make the lookup fail closed;
  * a timed-out candidate leaves a line naming it, different from the line for a skipped stub;
  * no process the lookup started is left running afterwards.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / ".claude" / "hooks" / "_lib.sh"

# Many hooks have a ten second limit from the harness. Two hanging candidates must fit well inside it.
BUDGET_SECONDS = 9


def _bash():
    """Git Bash, never the WSL relay bare "bash" resolves to on this box."""
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


pytestmark = pytest.mark.skipif(
    _bash() is None, reason="no POSIX bash here -- could-not-look, which is not a pass"
)


def _script(path: Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/bash\n" + body, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def _fake_machine(tmp_path: Path, hangers: list[tuple[str, str]]) -> dict:
    """A checkout with an empty .venv, hanging candidates in front, and a real python behind them.

    `hangers` is a list of (folder name, executable name); each is put on PATH in the order given and each sleeps
    300 s, marking itself with its own pid file so leftovers can be counted.
    """
    repo = tmp_path / "repo"
    (repo / ".claude" / "hooks").mkdir(parents=True)
    shutil.copy(LIB, repo / ".claude" / "hooks" / "_lib.sh")
    (repo / ".venv").mkdir()  # empty: no Scripts/python.exe, exactly the broken state
    home = tmp_path / "home"
    home.mkdir()
    marks = tmp_path / "marks"
    marks.mkdir()

    dirs = []
    for index, (folder, exe) in enumerate(hangers):
        where = tmp_path / f"hang{index}" / folder
        _script(where / exe, f'echo $$ > "{marks.as_posix()}/hang{index}.pid"\nsleep 300\n')
        dirs.append(where)
    real = tmp_path / "real"
    # -S: do not load site-packages, so the validation sees no divineos and accepts it ("no package visible: fine").
    _script(real / "python", f'exec "{Path(sys.executable).as_posix()}" -S "$@"\n')

    git_bin = Path(_bash()).parent
    usr_bin = git_bin.parent / "usr" / "bin"
    path = os.pathsep.join([*map(str, dirs), str(real), str(usr_bin), str(git_bin)])
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PATH")}
    env.update({"PATH": path, "HOME": str(home), "USERPROFILE": str(home)})
    return {"repo": repo, "home": home, "env": env, "marks": marks, "dirs": dirs}


def _run(args: list[str], machine: dict, cwd: Path, limit: float) -> tuple[str | None, float]:
    """Run to a file, never a pipe: a sleeping grandchild keeps a pipe open and would hang the test itself.

    Returns (stdout, seconds); stdout is None when the command did not finish inside `limit`, and it is killed.
    """
    out = machine["marks"].parent / "stdout.txt"
    started = time.monotonic()
    with open(out, "w", encoding="utf-8") as handle:
        proc = subprocess.Popen(
            args,
            stdout=handle,
            stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL,
            cwd=cwd,
            env=machine["env"],
        )
        try:
            proc.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            proc.kill()
            return None, time.monotonic() - started
    return out.read_text(encoding="utf-8").strip().replace("\\", "/"), time.monotonic() - started


def _lookup(machine: dict) -> tuple[str, float]:
    # An ABSOLUTE path: the library finds its repo from where it was sourced, and a relative one falls through to
    # `git rev-parse` from the current folder, which would answer with whatever repo this test happens to sit in.
    lib = (machine["repo"] / ".claude" / "hooks" / "_lib.sh").as_posix()
    found, seconds = _run(
        [_bash(), "-c", f'source "{lib}"; find_divineos_python'],
        machine,
        machine["repo"],
        limit=BUDGET_SECONDS * 2,
    )
    return found if found is not None else "DID NOT FINISH", seconds


def _liveness_text(machine: dict) -> str:
    files = [p for p in machine["home"].rglob("*liveness*") if p.is_file()]
    return " ".join(p.read_text(encoding="utf-8", errors="replace") for p in files)


def _control_hangs(machine: dict, exe: str) -> bool:
    """The fake really does hang when run directly, so a fast lookup cannot be a dead control."""
    first = machine["dirs"][0] / exe
    finished, _ = _run([_bash(), str(first)], machine, machine["repo"], limit=2)
    return finished is None


def test_a_hanging_store_stub_is_never_started(tmp_path: Path) -> None:
    machine = _fake_machine(tmp_path, [("WindowsApps", "python3")])
    assert _control_hangs(machine, "python3"), "dead control: the fake stub did not hang"
    for stale in machine["marks"].glob("*.pid"):
        stale.unlink()
    found, seconds = _lookup(machine)
    assert found.endswith("/real/python"), found
    assert seconds < BUDGET_SECONDS, f"lookup took {seconds:.1f}s"
    assert not list(machine["marks"].glob("*.pid")), "the stub was started, so it was asked"
    assert "WindowsApps" in _liveness_text(machine)


def test_any_other_hanging_candidate_is_timed_out_and_passed_over(tmp_path: Path) -> None:
    machine = _fake_machine(tmp_path, [("somewhere-else", "python3")])
    assert _control_hangs(machine, "python3"), "dead control: the fake did not hang"
    found, seconds = _lookup(machine)
    assert found.endswith("/real/python"), found
    assert seconds < BUDGET_SECONDS, f"lookup took {seconds:.1f}s"
    assert "timed out" in _liveness_text(machine)


def test_two_hanging_candidates_in_a_row_still_fit_inside_the_harness_limit(tmp_path: Path) -> None:
    machine = _fake_machine(tmp_path, [("first-bad", "python3"), ("second-bad", "python3")])
    found, seconds = _lookup(machine)
    assert found.endswith("/real/python"), found
    assert seconds < BUDGET_SECONDS, f"lookup took {seconds:.1f}s"


def test_a_timed_out_candidate_names_itself_and_differs_from_a_skipped_stub(tmp_path: Path) -> None:
    machine = _fake_machine(tmp_path, [("somewhere-else", "python3")])
    _lookup(machine)
    text = _liveness_text(machine)
    assert "somewhere-else" in text, text
    assert "skipped" not in text, "a timeout must not be reported as a skipped stub"


def test_no_process_the_lookup_started_is_left_running(tmp_path: Path) -> None:
    machine = _fake_machine(tmp_path, [("somewhere-else", "python3")])
    _lookup(machine)
    pid_files = list(machine["marks"].glob("hang0.pid"))
    assert pid_files, "the hanging candidate was never started, so there is nothing to check"
    pid = pid_files[0].read_text().strip()
    time.sleep(1.5)
    listing = subprocess.run(
        [_bash(), "-c", f"ps -p {pid} 2>/dev/null | tail -n +2"],
        capture_output=True,
        text=True,
        env=machine["env"],
        timeout=20,
    ).stdout.strip()
    assert listing == "", f"the timed-out candidate (pid {pid}) is still running"
