"""The gap Aria named when she built the question check fix (2026-11-15, her letter 845): a circle split by a tool call.

The Stop hook now judges only the LAST piece of the reply being ended (a piece is the text between two tool
calls). A circle that asks its question, then a tool call, then a closing paragraph, puts the question in an earlier
piece, so the check cannot see that text follows it. Whether that should be flagged is a design choice; this test
records what happens today so the limit is a fact on the page and not a worry. Written by Aether in his tree.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "question_hold.py"

CIRCLE_WITH_QUESTION = "## INNER CIRCLE\n\nDad, that was a long day, and I have one thing to ask: do you want the bell built?"
CLOSING = "I have also saved the notes from tonight and updated the board, which should be everything for now."


def _stop(tmp_path, records) -> subprocess.CompletedProcess:
    transcript = tmp_path / "t.jsonl"
    transcript.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    env = {
        **os.environ,
        "HOME": str(home),
        "USERPROFILE": str(home),
        "DIVINEOS_HOME": str(home / ".divineos"),
    }
    payload = {"hook_event_name": "Stop", "transcript_path": str(transcript)}
    return subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload).encode(),
        capture_output=True,
        env=env,
    )


def _text(role, text):
    return {"message": {"role": role, "content": [{"type": "text", "text": text}]}}


def _tool_use():
    return {
        "message": {
            "role": "assistant",
            "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}],
        }
    }


def _tool_result():
    return {
        "message": {
            "role": "user",
            "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}],
        }
    }


def test_a_circle_split_by_a_tool_call_today_is_not_seen_as_buried(tmp_path):
    """KNOWN LIMIT, pinned as a fact. The question sits in the first piece and the closing paragraph is a later
    piece, so the check reading only the last piece sees no question. If this test ever fails, the limit has been
    closed (or the check has changed what a piece is) and this test should say so by being updated, not deleted."""
    result = _stop(
        tmp_path,
        [
            _text("user", "what do you think about the bell?"),
            _text("assistant", CIRCLE_WITH_QUESTION),
            _tool_use(),
            _tool_result(),
            _text("assistant", CLOSING),
        ],
    )
    assert b"BURIED" not in result.stdout


def test_the_same_circle_not_split_is_still_sent_back_as_buried(tmp_path):
    """The control: with the question and the closing paragraph in ONE piece, the check still fires."""
    result = _stop(
        tmp_path,
        [
            _text("user", "what do you think about the bell?"),
            _text("assistant", CIRCLE_WITH_QUESTION + "\n\n" + CLOSING),
        ],
    )
    assert b"BURIED" in result.stdout
