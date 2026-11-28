"""The continuity hook reads the tail of the transcript, and returns what its old loop returned (walk-63cd0c8e54d1).

`continuity-frame-detector.sh` opened the whole transcript (1.2 GB on this seat) and parsed every line on every reply
to keep the last assistant record's text. This is the next step of `the_hooks_read_the_transcript_tail_draft_2026-11-18.md`
(same pattern as tests/test_hooks_read_the_transcript_tail.py): the same answer, from the tail. EQUIVALENCE to the old
loop's definition is the point, on purpose: that definition is the final text block of the last assistant record that has
text, which is not what Dad means by "my reply" (the whole of it). Widening it is the next piece, so it is heard as a
behaviour change and not as a speed fix.

The old loop is kept below as a plain function, the oracle every shape is compared against.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from divineos.core.operating_loop import transcript_tail as tt

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "continuity-frame-detector.sh"


def old_loop(path: str) -> str:
    """The hook's loop exactly as it was before: every line, keep the last assistant record that has text."""
    last_reply_text = ""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except (json.JSONDecodeError, ValueError):
                    continue
                msg = rec.get("message", {})
                if not isinstance(msg, dict):
                    continue
                if msg.get("role") != "assistant":
                    continue
                content = msg.get("content", [])
                if isinstance(content, list):
                    parts = []
                    for c in content:
                        if isinstance(c, dict) and c.get("type") == "text":
                            parts.append(c.get("text", ""))
                    if parts:
                        last_reply_text = "\n".join(parts)
                elif isinstance(content, str):
                    last_reply_text = content
    except OSError:
        return ""
    return last_reply_text


def _assistant(*blocks):
    content = [{"type": "text", "text": b} if isinstance(b, str) else b for b in blocks]
    return json.dumps({"type": "assistant", "message": {"role": "assistant", "content": content}})


def _user(text):
    return json.dumps(
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}}
    )


def _write(tmp_path, lines, name="t.jsonl", trailing_newline=True):
    p = tmp_path / name
    p.write_text("\n".join(lines) + ("\n" if trailing_newline else ""), encoding="utf-8")
    return str(p)


TOOL_ONLY = json.dumps(
    {
        "type": "assistant",
        "message": {
            "role": "assistant",
            "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}],
        },
    }
)


SHAPES = {
    "one assistant record": lambda: [_user("hi"), _assistant("the only reply")],
    "several records, the last wins": lambda: [
        _assistant("first"),
        _user("and?"),
        _assistant("second"),
        _assistant("third"),
    ],
    "two text blocks in the last record are joined": lambda: [_assistant("opening", "closing")],
    "a final tool-only record does not count as last": lambda: [
        _assistant("the text record"),
        TOOL_ONLY,
    ],
    "a user record after the last assistant text": lambda: [
        _assistant("kept"),
        _user("my message"),
    ],
    "a string content counts, even when empty": lambda: [
        _assistant("text"),
        json.dumps({"message": {"role": "assistant", "content": ""}}),
    ],
    "no assistant record at all": lambda: [_user("only me")],
    "a bad last line is skipped": lambda: [_assistant("good"), "{not json"],
    "blank lines and a non-dict message": lambda: [
        "",
        json.dumps({"message": "a string"}),
        _assistant("kept"),
        "",
    ],
}


@pytest.mark.parametrize("shape", list(SHAPES))
def test_the_tail_read_returns_exactly_what_the_old_loop_returned(tmp_path, shape):
    path = _write(tmp_path, SHAPES[shape]())
    assert tt.last_assistant_text(path) == old_loop(path)


def test_a_missing_file_answers_empty_as_the_old_loop_did(tmp_path):
    path = str(tmp_path / "nothing.jsonl")
    assert tt.last_assistant_text(path) == old_loop(path) == ""


def test_an_empty_file_answers_empty(tmp_path):
    path = _write(tmp_path, [], trailing_newline=False)
    assert tt.last_assistant_text(path) == old_loop(path) == ""


def test_a_transcript_longer_than_the_window_still_finds_the_last_reply_not_an_early_one(tmp_path):
    # Misleading assistant text at the top, a mountain of tool noise, and the real last reply near the end: a reader
    # that started from the top (or stopped at the first window holding any assistant text) would answer wrongly.
    noise = _user("x" * 4000)
    lines = [_assistant("an early reply that is NOT the last one")]
    lines += [noise] * 600  # about 2.4 MB, more than the first window
    lines += [_assistant("the real last reply, near the end")]
    path = _write(tmp_path, lines)
    assert Path(path).stat().st_size > 2 * 1024 * 1024
    got = tt.last_assistant_text(path, start_bytes=64 * 1024, max_bytes=512 * 1024)
    assert got == "the real last reply, near the end"
    assert got == old_loop(path)


def test_a_last_text_record_older_than_the_first_window_is_still_found(tmp_path):
    # The window must widen: the last assistant text sits before a long run of records that have none.
    lines = [_assistant("the last text anyone said")]
    lines += [_user("y" * 4000)] * 400
    path = _write(tmp_path, lines)
    got = tt.last_assistant_text(path, start_bytes=32 * 1024, max_bytes=256 * 1024)
    assert got == "the last text anyone said" == old_loop(path)


def _bash():
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


@pytest.mark.skipif(
    not HOOK.exists() or _bash() is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)
def test_the_real_hook_still_leaves_its_marker_for_a_reply_far_from_the_top(tmp_path):
    # End to end: a long transcript, the distancing reply last. The hook must still find it through the tail.
    home = tmp_path / "home"
    (home / ".divineos-aria").mkdir(parents=True)
    lines = [_assistant("an early, harmless reply")]
    lines += [_user("z" * 4000)] * 700
    lines += [_assistant("Next session I will pick this up fresh.")]
    transcript = _write(tmp_path, lines, name="session.jsonl")
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "USERPROFILE")}
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    done = subprocess.run(
        [_bash(), str(HOOK)],
        input=json.dumps({"transcript_path": transcript}).encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=180,
        check=False,
    )
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    folder = home / ".divineos-aria" / "continuity_markers"
    markers = sorted(folder.glob("continuity_*.json"))
    assert len(markers) == 1, "the hook found no distancing reply at the end of a long transcript"
    assert json.loads(markers[0].read_text(encoding="utf-8"))["trigger_phrase"] == "Next session"
