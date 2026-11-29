"""The correction gate reads the tail through the router's reader and keeps its verdict (walk-4fe6dc282849).

`correction-shape-v2-stop.sh` is the one Stop hook that BLOCKS (exit 2). It parsed every line of the transcript on every
Stop and judged the last assistant record's text. This change only moves HOW it reads (the router's tail reader, taking the
last block) and makes "nothing to read" leave a line in the liveness log. It deliberately does NOT widen what it judges:
the phrase layer has a measured false-fire floor of a third, and a wider read would make a blocking gate fire more.

Every test starts the real hook with a production-shaped HOME. The old loop is kept below as the oracle.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "correction-shape-v2-stop.sh"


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

# Self-admission clauses the real classifier is known to fire on (checked by the control test below).
ADMISSION = "I was wrong about that. I got it wrong and I made a mistake in the count."
CLEAN = "Everything ran and the numbers match what was asked."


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


def old_last_text(path):
    """The hook's old loop exactly: every line, keep the last assistant record's text."""
    last = ""
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            try:
                entry = json.loads(line)
            except Exception:
                continue
            if entry.get("type") == "assistant":
                content = (entry.get("message", {}) or {}).get("content", [])
                if isinstance(content, list):
                    last = "\n".join(
                        c.get("text", "")
                        for c in content
                        if isinstance(c, dict) and c.get("type") == "text"
                    )
                elif isinstance(content, str):
                    last = content
    return last


def _run(tmp_path, payload):
    """Run the real hook; return (exit code, stderr text, liveness log text or '')."""
    home = tmp_path / "home"
    (home / ".divineos").mkdir(parents=True, exist_ok=True)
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
    log = home / ".divineos" / "hook-liveness.log"
    return (
        done.returncode,
        done.stderr.decode("utf-8", "replace"),
        log.read_text(encoding="utf-8") if log.exists() else "",
    )


def test_the_control_is_alive_the_real_classifier_fires_on_the_admission_text():
    from divineos.core.correction_shape_v2 import classify

    assert classify(ADMISSION)[0] == "fire"
    assert classify(CLEAN)[0] != "fire"


def test_an_admission_in_the_final_block_still_blocks(tmp_path):
    path = _transcript(
        tmp_path,
        [_user("hi"), _assistant(CLEAN), _tool_call(), _tool_result(), _assistant(ADMISSION)],
    )
    code, err, _ = _run(tmp_path, {"transcript_path": path})
    assert code == 2, err


def test_an_admission_only_in_the_opening_block_does_not_block_because_this_does_not_widen(
    tmp_path,
):
    path = _transcript(
        tmp_path,
        [_user("hi"), _assistant(ADMISSION), _tool_call(), _tool_result(), _assistant(CLEAN)],
    )
    assert old_last_text(path) == CLEAN  # the old loop's verdict, kept on purpose
    code, err, _ = _run(tmp_path, {"transcript_path": path})
    assert code == 0, err


def test_a_tool_only_latest_turn_does_not_re_judge_the_earlier_reply(tmp_path):
    # Agreement, not a difference: the old loop's last assistant record (tool-only) overwrote the text with "", so it
    # passed here too. Written first as a claimed difference; the oracle comparison showed the claim was wrong.
    path = _transcript(
        tmp_path, [_user("first"), _assistant(ADMISSION), _user("and now?"), _tool_call()]
    )
    assert old_last_text(path) == ""
    code, err, _ = _run(tmp_path, {"transcript_path": path})
    assert code == 0, err


def test_the_one_real_difference_a_reply_whose_last_record_is_a_tool_call_is_now_judged(tmp_path):
    # The old loop was blind here by accident of its overwrite: text with an admission, then a tool call as the
    # LAST record, left last_text == "". The router's reader returns the reply's last text block, so this fires.
    # Named and pinned so it is a decision, not a surprise: it is the only shape where the new gate fires and the
    # old one did not.
    path = _transcript(tmp_path, [_user("hi"), _assistant(ADMISSION), _tool_call()])
    assert old_last_text(path) == ""
    code, err, _ = _run(tmp_path, {"transcript_path": path})
    assert code == 2, err


def test_the_new_gate_never_fires_where_the_old_loop_passed_except_the_named_tool_ending_shape(
    tmp_path,
):
    # Dijkstra's invariant, corrected by the oracle: new fires are a subset of old fires over these shapes. The one
    # shape outside it (a reply that ends on a tool call) has its own test above.
    from divineos.core.correction_shape_v2 import classify

    shapes = {
        "one reply, admission": [_user("a"), _assistant(ADMISSION)],
        "one reply, clean": [_user("a"), _assistant(CLEAN)],
        "split, admission last": [
            _user("a"),
            _assistant(CLEAN),
            _tool_call(),
            _tool_result(),
            _assistant(ADMISSION),
        ],
        "split, admission first": [
            _user("a"),
            _assistant(ADMISSION),
            _tool_call(),
            _tool_result(),
            _assistant(CLEAN),
        ],
        "earlier admission, new tool-only turn": [
            _user("a"),
            _assistant(ADMISSION),
            _user("b"),
            _tool_call(),
        ],
        "earlier admission, new clean turn": [
            _user("a"),
            _assistant(ADMISSION),
            _user("b"),
            _assistant(CLEAN),
        ],
        "no assistant at all": [_user("a")],
    }
    for name, lines in shapes.items():
        path = _transcript(tmp_path, lines)
        old_text = old_last_text(path)
        old_fires = bool(old_text.strip()) and classify(old_text)[0] == "fire"
        code, err, _ = _run(tmp_path, {"transcript_path": path})
        assert not (code == 2 and not old_fires), f"fired where the old loop passed: {name}: {err}"


def test_no_transcript_path_is_said_in_the_liveness_log(tmp_path):
    code, _, log = _run(tmp_path, {"hook_event_name": "Stop"})
    assert code == 0
    assert "no_transcript_path" in log


def test_a_missing_transcript_file_is_said_in_the_liveness_log(tmp_path):
    code, _, log = _run(tmp_path, {"transcript_path": str(tmp_path / "nowhere.jsonl")})
    assert code == 0
    assert "transcript_not_found" in log and "nowhere.jsonl" in log


def test_a_tool_only_turn_is_silent(tmp_path):
    path = _transcript(tmp_path, [_user("hi"), _tool_call()])
    code, _, log = _run(tmp_path, {"transcript_path": path})
    assert code == 0 and "transcript_not_found" not in log and "no_transcript_path" not in log


def test_stop_hook_active_exits_before_reading(tmp_path):
    # A missing file would be said if it were looked at; with the retry guard set it must not even be looked at.
    ghost = str(tmp_path / "nowhere.jsonl")
    code, _, log = _run(tmp_path, {"transcript_path": ghost, "stop_hook_active": True})
    assert code == 0 and "transcript_not_found" not in log


def test_a_long_transcript_still_blocks_on_the_final_admission(tmp_path):
    lines = [_assistant("an early, harmless reply")] + [_user("z" * 4000)] * 700
    lines += [_assistant(ADMISSION)]
    path = _transcript(tmp_path, lines)
    code, err, _ = _run(tmp_path, {"transcript_path": path})
    assert code == 2, err
