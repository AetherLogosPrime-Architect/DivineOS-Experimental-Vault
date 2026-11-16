"""The commit-time WWND prime runs inside the PreToolUse doorbell, not as its own shell hook.

wwnd-tool-prime.sh started a shell, then Python twice per tool call (trigger, then event log), and was the
third-largest PreToolUse hook by time in the 2026-11-15 session (about 4,905 s over 1,107 runs, 558
cancelled), while speaking on a minority of calls. Behind the router it is one process, not three, with the
SAME words and the SAME decision.

This pins: the surface speaks exactly what the archived shell hook spoke, stays silent where it stayed
silent, writes the same event row, is registered in the router, and is no longer a shell hook. The older
behaviour tests (chains, edits, read-only, the known `git -C` hole) live in
test_the_commit_prime_reads_every_segment.py and now run against the surface.

Walk: walk-a431c227d471. Draft: docs/drafts/finish_the_hooks_move_wwnd_tool_prime_behind_the_router_draft_2026-11-15.md
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
ARCHIVED = REPO / "docs" / "archives" / "retired_hooks" / "wwnd-tool-prime.sh"
SETTINGS = REPO / ".claude" / "settings.json"


def _bash():
    git = shutil.which("git")
    for cand in (
        str(Path(git).with_name("bash.exe")) if git else "",
        str(Path(git).parents[1] / "bin" / "bash.exe") if git else "",
        shutil.which("bash") or "",
    ):
        if cand and os.path.exists(cand):
            try:
                probe = subprocess.run(
                    [cand, "-c", "echo ok"], capture_output=True, text=True, timeout=20
                )
            except (OSError, subprocess.SubprocessError):
                continue
            if probe.stdout.strip() == "ok":
                return cand
    return None


def _surface(payload, home, monkeypatch):
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    from divineos.core.hook_surfaces import wwnd_tool_prime_surface

    return wwnd_tool_prime_surface(payload)


def _bash_payload(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


def test_the_surface_speaks_for_a_commit_and_says_it_spoke(tmp_path, monkeypatch):
    out = _surface(_bash_payload("git commit -m x"), tmp_path, monkeypatch)
    assert out.state == "spoke"
    assert out.output.startswith("## WWND TOOL PRIME (commit-time, substrate-mod imminent)")
    assert not out.refused


def test_the_surface_is_silent_and_says_so_for_read_only_commands_and_edits(tmp_path, monkeypatch):
    for payload in (
        _bash_payload("grep -rn foo src/"),
        _bash_payload(""),
        {"tool_name": "Edit", "tool_input": {"file_path": "x"}},
        {"tool_name": "Read", "tool_input": {"file_path": "x"}},
    ):
        out = _surface(payload, tmp_path, monkeypatch)
        assert out.state == "nothing-to-say" and out.output == ""


def test_a_commit_behind_a_chain_speaks(tmp_path, monkeypatch):
    assert (
        _surface(
            _bash_payload("bash scripts/checks.sh && git commit -m x"), tmp_path, monkeypatch
        ).state
        == "spoke"
    )


def test_every_decision_is_recorded_in_the_same_log_the_shell_hook_wrote(tmp_path, monkeypatch):
    _surface(_bash_payload("git commit -m x"), tmp_path, monkeypatch)
    _surface(_bash_payload("ls"), tmp_path, monkeypatch)
    log = tmp_path / ".divineos" / "wwnd_tool_prime_events.jsonl"
    rows = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [r["fired"] for r in rows] == [True, False]
    assert {"ts", "day", "session_id", "fired"} <= set(rows[0])


@pytest.mark.skipif(
    _bash() is None or not ARCHIVED.exists(), reason="needs a working bash and the archived hook"
)
def test_the_words_are_byte_identical_to_the_archived_shell_hook(tmp_path, monkeypatch):
    env = dict(os.environ, HOME=str(tmp_path), USERPROFILE=str(tmp_path))
    old = subprocess.run(
        [_bash(), str(ARCHIVED)],
        input=json.dumps(_bash_payload("git commit -m x")),
        capture_output=True,
        text=True,
        cwd=str(REPO),
        timeout=180,
        env=env,
    ).stdout
    assert old.strip(), "the archived hook said nothing, so this compares nothing"
    new = _surface(_bash_payload("git commit -m x"), tmp_path / "other", monkeypatch).output
    assert old.strip() == new.strip()


def test_the_router_carries_it_and_settings_no_longer_does():
    from divineos.core.hook_router import registered
    from divineos.core.hook_surfaces import install

    install()
    assert "wwnd_tool_prime" in registered("PreToolUse")
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    commands = [
        h.get("command", "")
        for groups in settings["hooks"].values()
        for g in groups
        for h in g.get("hooks", [])
    ]
    assert [c for c in commands if "wwnd-tool-prime.sh" in c] == []
