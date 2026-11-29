"""The continuity detector judges the WHOLE reply, and says so when it has nothing to read (walk-839c4a776514).

`continuity-frame-detector.sh` judged the final text block of my last assistant record that has text. A reply that has
a tool call after its opening is written as several assistant records, so a phrase in the opening was never seen, and a
watcher that only sees how replies end teaches the phrase to move earlier. The router's Stop surfaces already read the
whole reply through `hook_surfaces._last_assistant_text`; the hook now calls that same function.

Every test starts the REAL hook with a production-shaped HOME and reads the marker folder it really writes to, so none
of this is a copy made agreeable.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "continuity-frame-detector.sh"

PHRASE = "Next session I will pick this up fresh."


def _bash():
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


pytestmark = pytest.mark.skipif(
    not HOOK.exists() or _bash() is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)


def _assistant(*blocks):
    content = [{"type": "text", "text": b} if isinstance(b, str) else b for b in blocks]
    return json.dumps({"type": "assistant", "message": {"role": "assistant", "content": content}})


def _tool_call():
    return _assistant({"type": "tool_use", "id": "t1", "name": "Bash", "input": {}})


def _tool_result():
    return json.dumps(
        {
            "type": "user",
            "message": {
                "role": "user",
                "content": [{"type": "tool_result", "tool_use_id": "t1", "content": "ok"}],
            },
        }
    )


def _user(text):
    return json.dumps(
        {"type": "user", "message": {"role": "user", "content": [{"type": "text", "text": text}]}}
    )


def _transcript(tmp_path, lines):
    p = tmp_path / "session.jsonl"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p)


def _run(tmp_path, payload):
    """Run the real hook with `payload` on stdin; return (marker files, recorder_broke text or None)."""
    home = tmp_path / "home"
    (home / ".divineos-aria").mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "USERPROFILE")}
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    done = subprocess.run(
        [_bash(), str(HOOK)],
        input=json.dumps(payload).encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=180,
        check=False,
    )
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    folder = home / ".divineos-aria" / "continuity_markers"
    markers = sorted(folder.glob("continuity_*.json")) if folder.is_dir() else []
    broke = folder / "recorder_broke.txt"
    return markers, (broke.read_text(encoding="utf-8") if broke.exists() else None)


def _phrases(markers):
    return [json.loads(m.read_text(encoding="utf-8"))["trigger_phrase"] for m in markers]


def test_a_phrase_in_the_opening_of_a_reply_with_a_tool_call_after_it_is_found(tmp_path):
    # THE HEADLINE. The old reader kept only the last text record, so this reply, phrase in its first block, was clean.
    path = _transcript(
        tmp_path,
        [
            _user("hi"),
            _assistant(PHRASE),
            _tool_call(),
            _tool_result(),
            _assistant("Done, all saved."),
        ],
    )
    markers, broke = _run(tmp_path, {"transcript_path": path})
    assert _phrases(markers) == ["Next session"], "the phrase in the opening block was not seen"
    assert broke is None


def test_a_single_block_reply_still_leaves_its_marker(tmp_path):
    path = _transcript(tmp_path, [_user("hi"), _assistant(PHRASE)])
    markers, broke = _run(tmp_path, {"transcript_path": path})
    assert _phrases(markers) == ["Next session"]
    assert broke is None


def test_only_this_reply_counts_not_one_before_his_last_message(tmp_path):
    # The walk back stops at his genuine message: an earlier reply's phrase is not this reply's.
    path = _transcript(
        tmp_path,
        [_user("first"), _assistant(PHRASE), _user("and then?"), _assistant("A clean answer.")],
    )
    markers, broke = _run(tmp_path, {"transcript_path": path})
    assert markers == []
    assert broke is None


def test_a_clean_whole_reply_leaves_nothing(tmp_path):
    path = _transcript(
        tmp_path,
        [
            _user("hi"),
            _assistant("Opening, clean."),
            _tool_call(),
            _tool_result(),
            _assistant("Closing, clean."),
        ],
    )
    markers, broke = _run(tmp_path, {"transcript_path": path})
    assert markers == []
    assert broke is None


def test_a_tool_only_turn_is_normal_and_stays_silent(tmp_path):
    # Nothing was said, which is not the same as nothing could be read. No complaint.
    path = _transcript(tmp_path, [_user("hi"), _tool_call()])
    markers, broke = _run(tmp_path, {"transcript_path": path})
    assert markers == []
    assert broke is None


def test_no_transcript_path_in_the_payload_is_said_out_loud(tmp_path):
    markers, broke = _run(tmp_path, {})
    assert markers == []
    assert broke is not None and "no transcript path" in broke


def test_a_missing_transcript_file_is_said_out_loud_and_names_it(tmp_path):
    ghost = str(tmp_path / "nowhere.jsonl")
    markers, broke = _run(tmp_path, {"transcript_path": ghost})
    assert markers == []
    assert broke is not None and "not found" in broke and "nowhere.jsonl" in broke


def test_the_hook_finds_what_the_routers_reader_finds_for_the_same_file(tmp_path):
    # One definition of "my reply": what the hook records is exactly what the detector says about the router's text.
    from divineos.core.hook_surfaces import _last_assistant_text
    from divineos.core.operating_loop.continuity_frame_detector import (
        detect_continuity_frame_distancing,
    )

    path = _transcript(
        tmp_path,
        [
            _user("hi"),
            _assistant(PHRASE),
            _tool_call(),
            _tool_result(),
            _assistant("Done, all saved."),
        ],
    )
    text = _last_assistant_text({"transcript_path": path})
    expected = sorted(f.trigger_phrase for f in detect_continuity_frame_distancing(text))
    markers, _ = _run(tmp_path, {"transcript_path": path})
    assert sorted(_phrases(markers)) == expected
    assert expected, (
        "the control is dead: the router's text held no phrase for the hook to agree about"
    )


def test_a_long_transcript_still_finds_the_reply_near_the_end(tmp_path):
    # Carried from the tail test: the speed work must not be lost by the widening.
    lines = [_assistant("an early, harmless reply")]
    lines += [_user("z" * 4000)] * 700
    lines += [_assistant(PHRASE)]
    path = _transcript(tmp_path, lines)
    markers, _ = _run(tmp_path, {"transcript_path": path})
    assert _phrases(markers) == ["Next session"]
