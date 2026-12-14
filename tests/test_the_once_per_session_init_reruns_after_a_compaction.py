"""Dad 2026-11-10: there is no session start here, only compactions. The init roster (briefing,
character sheet, my recording of him, Aletheia's harvest, the ranking clause, ear, resolver
health) runs once per session key and then leaves a marker, so after a compaction empties my
context nothing reloads them. The compaction hook clears the marker; the next prompt reruns it."""

import json
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESET = ROOT / ".claude" / "hooks" / "session-init-reset-at-compaction.sh"
SETTINGS = ROOT / ".claude" / "settings.json"


def _git_bash() -> str:
    """A bash PROVEN to run a script (asked to exit 7). By name on Windows the search can reach
    the WSL stub, which runs nothing; look beside git first."""
    candidates: list[Path] = []
    git = shutil.which("git")
    if git:
        here = Path(git)
        candidates += [here.parents[1] / "bin" / "bash.exe", here.parents[2] / "bin" / "bash.exe"]
    found = shutil.which("bash")
    if found:
        candidates.append(Path(found))
    for c in candidates:
        if (
            c.is_file()
            and subprocess.run([str(c), "-c", "exit 7"], capture_output=True).returncode == 7
        ):
            return str(c)
    raise AssertionError("no working bash found")


def _run(home: Path, payload: dict) -> subprocess.CompletedProcess:
    env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home)}
    return subprocess.run(
        [_git_bash(), str(RESET)],
        input=json.dumps(payload).encode(),
        capture_output=True,
        env=env,
        timeout=30,
        cwd=str(ROOT),
    )


def test_a_compaction_clears_this_sessions_markers(tmp_path: Path) -> None:
    d = tmp_path / ".divineos" / "session_init"
    d.mkdir(parents=True)
    (d / "abc123.done").write_text("x")
    (d / "abc123.started").write_text("x\n")
    other = d / "zzz999.done"
    other.write_text("x")
    p = _run(tmp_path, {"session_id": "abc123", "source": "compact"})
    assert p.returncode == 0, p.stderr
    assert not (d / "abc123.done").exists()
    assert not (d / "abc123.started").exists()
    assert other.exists(), "another session's marker must not be touched"


def test_a_compaction_also_clears_this_sessions_memory_link_ledger(tmp_path: Path) -> None:
    """2026-12-14: the memory link's shown-ledger (core/link_shown_ledger.py) lives beside the markers and is cleared by
    this same hook, so a card the link already printed into the emptied context may come back once. Another session's
    ledger is never touched. Taleb, on walk-05f6be3c2904: one added name in a delete list is what gets forgotten."""
    d = tmp_path / ".divineos" / "session_init"
    d.mkdir(parents=True)
    (d / "abc123.done").write_text("x")
    (d / "abc123.link_shown.json").write_text("{}")
    other = d / "zzz999.link_shown.json"
    other.write_text("{}")
    p = _run(tmp_path, {"session_id": "abc123", "source": "compact"})
    assert p.returncode == 0, p.stderr
    assert not (d / "abc123.done").exists(), "control: the hook ran"
    assert not (d / "abc123.link_shown.json").exists()
    assert other.exists(), "another session's ledger must not be touched"


def test_no_markers_is_fine(tmp_path: Path) -> None:
    p = _run(tmp_path, {"session_id": "nothing-here", "source": "compact"})
    assert p.returncode == 0


def test_the_reset_is_a_session_start_hook() -> None:
    s = json.loads(SETTINGS.read_text(encoding="utf-8"))
    cmds = [h["command"] for g in s["hooks"]["SessionStart"] for h in g["hooks"]]
    assert any("session-init-reset-at-compaction.sh" in c for c in cmds)
