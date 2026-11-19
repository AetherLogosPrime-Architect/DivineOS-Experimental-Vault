"""The ritual's own messages carry the not-a-cliff sign, so the reminder arrives at the moment it stops me.

Dad, 2026-11-19: "you could also attach it to trigger to memory the moment the ritual stops you so you are reminded as
it happens", then "a sign at the door always helps as long as you see it".

THE FEAR THIS ANSWERS. That afternoon the ritual held my tools mid-change and left a file half-edited, and I came out of
it choosing to pause "for a roomier start". The memory note names the cause and the answer (order each edit so the file is
whole at every step, and keep going). The link brings that note one turn late; this puts a short sign in the ritual's own
text, which lands in front of me at the stop itself.

WHAT IS PINNED, running the real hook in both of its modes:
  * the prompt notice (exit 0) and the tool hold (exit 2) both print the sign, and both print the same lines;
  * the exit codes are unchanged by the sign (the sign only speaks), including a save into the memory folder passing;
  * BELOW the wall nothing prints, so the sign never appears where the ritual is not owed;
  * the sign names the memory page, and that page exists in the real memory folder (skipped when the folder is not here:
    could-not-look, which is not a pass), so a renamed note turns this red.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "auto-cycle-token-trigger.sh"
NOTE = "feedback_i-stop-or-defer-a-build-because-context-is-high-the-real-cause-was-a-half-applied-edit-dad-2026-11-19"


def _bash() -> str | None:
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


BASH = _bash()
pytestmark = pytest.mark.skipif(
    not HOOK.exists() or BASH is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)

PAST_THE_WALL = 990_000
BELOW_THE_WALL = 1_000


def _run(
    tmp_path: Path, event: str, tokens: int, target: str = "C:/work/src/a.py"
) -> tuple[int, str]:
    transcript = tmp_path / "session.jsonl"
    row = {"type": "assistant", "message": {"usage": {"input_tokens": tokens}}}
    transcript.write_text(json.dumps(row) + "\n", encoding="utf-8")
    env = {
        **os.environ,
        "AUTO_CYCLE_STATE_DIR": str(tmp_path),
        "AUTO_CYCLE_HOOK_EVENT": event,
        "DIVINEOS_PYTHON": sys.executable,
        "CLAUDE_CONFIG_DIR": str(tmp_path / "home" / ".claude"),
    }
    env.pop("AUTO_CYCLE_RITUAL_UNBLOCK", None)
    payload = json.dumps(
        {
            "transcript_path": str(transcript),
            "tool_name": "Write",
            "tool_input": {"file_path": target, "content": "x"},
        }
    )
    done = subprocess.run(
        [BASH, str(HOOK)],
        input=payload.encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=120,
    )
    return done.returncode, (done.stdout + done.stderr).decode("utf-8", "replace")


def _sign_lines(text: str) -> list[str]:
    return [ln for ln in text.splitlines() if ln.startswith("  SIGN")]


def test_the_prompt_notice_prints_the_sign_and_still_exits_clean(tmp_path) -> None:
    code, text = _run(tmp_path, "UserPromptSubmit", PAST_THE_WALL)
    assert code == 0
    assert "COMPACTION RITUAL OWED" in text
    assert _sign_lines(text), text
    assert NOTE in text


def test_the_tool_hold_prints_the_sign_and_still_stops(tmp_path) -> None:
    code, text = _run(tmp_path, "PreToolUse", PAST_THE_WALL)
    assert code == 2
    assert "HARD STOP" in text
    assert _sign_lines(text), text
    assert NOTE in text


def test_both_messages_print_the_same_sign(tmp_path) -> None:
    _, prompt = _run(tmp_path, "UserPromptSubmit", PAST_THE_WALL)
    _, hold = _run(tmp_path, "PreToolUse", PAST_THE_WALL)
    assert _sign_lines(prompt) == _sign_lines(hold)


def test_a_save_into_the_memory_folder_still_passes_and_prints_no_hard_stop(tmp_path) -> None:
    memory = (tmp_path / "home" / ".claude" / "projects" / "C--proj" / "memory" / "a.md").as_posix()
    code, text = _run(tmp_path, "PreToolUse", PAST_THE_WALL, target=memory)
    assert code == 0
    assert "HARD STOP" not in text


def test_below_the_wall_nothing_prints_the_sign(tmp_path) -> None:
    for event in ("UserPromptSubmit", "PreToolUse"):
        code, text = _run(tmp_path, event, BELOW_THE_WALL)
        assert code == 0
        assert not _sign_lines(text), (event, text)


def test_the_page_the_sign_names_exists_in_the_real_memory_folder() -> None:
    projects = Path.home() / ".claude" / "projects"
    folders = (
        [p / "memory" for p in projects.glob("*") if (p / "memory").is_dir()]
        if projects.exists()
        else []
    )
    if not folders:
        pytest.skip("no memory folder here -- could-not-look, which is not a pass")
    assert any((f / f"{NOTE}.md").exists() for f in folders)
