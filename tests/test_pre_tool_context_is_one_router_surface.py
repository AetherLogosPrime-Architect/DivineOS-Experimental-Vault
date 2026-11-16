"""The mid-turn context surfacer runs inside the PreToolUse doorbell, not as its own shell hook.

pre-tool-context.sh ran a shell, then (through remedy_pass_through) a Python process to ask whether the command was
somebody's way out, then a second Python process to call surface_mid_turn(tool_name, file_path): three process starts
per Edit, Read or Write to write a throttle row and maybe a context file. surface_mid_turn is the whole job and it does
not speak (its hook printed nothing); the doorbell calls it directly.

This pins: the surface does the same side effects the shell hook did (the same throttle row, the same context file
state), says nothing, declares nothing-to-say or could-not-run, is registered in the router, and is no longer a shell hook.

Walk: walk-7f6bc0175c58 (the one build walk). Draft: docs/drafts/hooks_read_the_last_page_not_the_whole_book_draft_2026-11-15.md
(slice 4 section). The module's own behaviour is pinned in test_mid_turn_surfacer.py.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
ARCHIVED = REPO / "docs" / "archives" / "retired_hooks" / "pre-tool-context.sh"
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


def _payload(tool, path):
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    return {"tool_name": tool, "tool_input": {key: path}}


def _run_surface(payload, home):
    """Run the surface in a child process with its own home, so the module-level paths follow that home."""
    code = (
        "import json,sys;from divineos.core.hook_surfaces import pre_tool_context_surface as s;"
        "o=s(json.loads(sys.stdin.read()));print(json.dumps({'state':o.state,'output':o.output,'refused':o.refused}))"
    )
    # DIVINEOS_HOME wins over HOME and over the checkout's own data-home marker, so nothing touches the real home.
    env = dict(
        os.environ,
        HOME=str(home),
        USERPROFILE=str(home),
        DIVINEOS_HOME=str(Path(home) / ".divineos"),
    )
    done = subprocess.run(
        [sys.executable, "-c", code],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=str(REPO),
        env=env,
        timeout=180,
    )
    assert done.returncode == 0, done.stderr[-400:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def _throttle_keys(home):
    p = Path(home) / ".divineos" / "mid_turn_throttle.json"
    return sorted(json.loads(p.read_text(encoding="utf-8"))) if p.exists() else []


def test_a_source_file_edit_writes_the_throttle_row_and_says_nothing(tmp_path):
    target = str(REPO / "src" / "divineos" / "core" / "m3_discipline.py")
    out = _run_surface(_payload("Edit", target), tmp_path)
    assert out["output"] == "" and not out["refused"]
    assert out["state"] == "nothing-to-say"
    assert _throttle_keys(tmp_path) == [target]


def test_a_tool_or_file_it_does_not_care_about_writes_nothing(tmp_path):
    for payload in (
        _payload("Bash", ""),
        _payload("Edit", "image.png"),
        {"tool_name": "Grep", "tool_input": {}},
    ):
        out = _run_surface(payload, tmp_path)
        assert out["state"] == "nothing-to-say" and out["output"] == ""
    assert _throttle_keys(tmp_path) == []


@pytest.mark.skipif(
    _bash() is None or not ARCHIVED.exists(), reason="needs a working bash and the archived hook"
)
def test_the_side_effects_match_the_archived_shell_hook(tmp_path):
    target = str(REPO / "src" / "divineos" / "core" / "m3_discipline.py")
    old_home, new_home = tmp_path / "old", tmp_path / "new"
    old_home.mkdir()
    new_home.mkdir()
    env = dict(
        os.environ,
        HOME=str(old_home),
        USERPROFILE=str(old_home),
        DIVINEOS_HOME=str(old_home / ".divineos"),
    )
    old = subprocess.run(
        [_bash(), str(ARCHIVED)],
        input=json.dumps(_payload("Edit", target)),
        capture_output=True,
        text=True,
        cwd=str(REPO),
        env=env,
        timeout=180,
    )
    assert old.stdout.strip() == ""  # the old hook said nothing either
    _run_surface(_payload("Edit", target), new_home)
    assert _throttle_keys(old_home) == _throttle_keys(new_home) == [target]
    old_ctx, new_ctx = (
        old_home / ".divineos" / "mid_turn_context.md",
        new_home / ".divineos" / "mid_turn_context.md",
    )
    assert old_ctx.exists() == new_ctx.exists()


def test_the_router_carries_it_and_settings_no_longer_does():
    from divineos.core.hook_router import registered
    from divineos.core.hook_surfaces import install

    install()
    assert "pre_tool_context" in registered("PreToolUse")
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    commands = [
        h.get("command", "")
        for groups in settings["hooks"].values()
        for g in groups
        for h in g.get("hooks", [])
    ]
    assert [c for c in commands if "pre-tool-context.sh" in c] == []
