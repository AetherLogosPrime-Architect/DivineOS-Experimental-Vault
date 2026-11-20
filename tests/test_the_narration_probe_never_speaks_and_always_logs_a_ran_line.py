"""The U1 probe (.claude/hooks/narration_probe.py): what the walk said it must be, pinned.

prereg-e3003c11d8a4, walk-251aadcc2b57. Run as the real script in a real process with a real transcript file, since
a hook is a process: it must print nothing to either stream, write a "ran" line before it reads anything, log a control,
find the marker I wrote, treat every failure as a named reason, never exit non-zero, and stop after 40 runs.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "narration_probe.py"


def _row(kind: str, text: str, tool_use: bool = False) -> dict:
    content: list[dict] = [{"type": "text", "text": text}]
    if tool_use:
        content.append({"type": "tool_use", "id": "t1", "name": "Bash", "input": {}})
    return {"type": kind, "message": {"role": kind, "content": content}}


def _run(tmp_path: Path, transcript: Path | None, extra_stdin: dict | None = None):
    log = tmp_path / "probe.log"
    payload = {"tool_name": "Bash", "transcript_path": str(transcript) if transcript else ""}
    payload.update(extra_stdin or {})
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPT)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env={"NARRATION_PROBE_LOG": str(log)},
        timeout=30,
    )
    rows = (
        [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
        if log.exists()
        else []
    )
    return done, rows


def _transcript(tmp_path: Path, rows: list[dict]) -> Path:
    path = tmp_path / "session.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    return path


def test_it_finds_the_marker_and_the_control_and_prints_nothing(tmp_path):
    transcript = _transcript(
        tmp_path,
        [
            _row("user", "hello there Dad's message"),
            _row("assistant", "going to run it. PROBE-MARKER-7", tool_use=True),
        ],
    )
    done, rows = _run(tmp_path, transcript)
    assert done.returncode == 0
    assert (
        done.stdout == "" and done.stderr == ""
    )  # anything it said would enter the transcript it reads
    assert rows[0]["event"] == "ran"  # written BEFORE anything is read
    read = rows[1]
    assert read["marker_found"] == "PROBE-MARKER-7"
    assert read["control_user_found"] is True
    assert read["tool_uses_in_that_message"] == 1
    assert read["tail80"].endswith("PROBE-MARKER-7")


def test_a_missing_marker_is_logged_as_none_not_as_a_pass(tmp_path):
    transcript = _transcript(
        tmp_path, [_row("user", "hi"), _row("assistant", "narration with no marker")]
    )
    done, rows = _run(tmp_path, transcript)
    assert done.returncode == 0
    assert rows[1]["marker_found"] is None
    assert rows[1]["control_user_found"] is True


def test_no_transcript_is_a_named_reason_and_exit_zero(tmp_path):
    done, rows = _run(tmp_path, None)
    assert done.returncode == 0 and done.stdout == "" and done.stderr == ""
    assert [r["event"] for r in rows] == ["ran", "read"]
    assert rows[1]["reason"] == "no transcript path or file"


def test_a_transcript_with_no_assistant_record_is_a_named_reason(tmp_path):
    done, rows = _run(tmp_path, _transcript(tmp_path, [_row("user", "only him")]))
    assert done.returncode == 0
    assert rows[1]["reason"] == "no assistant record after the last harness record"
    assert rows[1]["control_user_found"] is True


def test_my_text_and_my_tool_call_in_separate_records_are_read_together(tmp_path):
    # the first live run read only the last record (the bare tool call) and saw no text at all
    tool_result = {
        "type": "user",
        "message": {
            "role": "user",
            "content": [{"type": "tool_result", "tool_use_id": "t0", "content": "ok"}],
        },
    }
    bare_call = {
        "type": "assistant",
        "message": {
            "role": "assistant",
            "content": [{"type": "tool_use", "id": "t1", "name": "Bash", "input": {}}],
        },
    }
    transcript = _transcript(
        tmp_path,
        [
            _row("assistant", "old narration PROBE-MARKER-1"),
            tool_result,
            _row("assistant", "now PROBE-MARKER-2"),
            bare_call,
        ],
    )
    done, rows = _run(tmp_path, transcript)
    assert done.returncode == 0
    read = rows[1]
    assert read["marker_found"] == "PROBE-MARKER-2"  # not the older marker before the tool result
    assert read["records_of_mine"] == 2
    assert read["control_user_found"] is True and read["control_is_tool_result"] is True
    assert read["tool_uses_in_that_message"] == 1


def test_garbage_stdin_never_blocks_a_tool_call(tmp_path):
    log = tmp_path / "probe.log"
    done = subprocess.run(
        [sys.executable, "-I", str(SCRIPT)],
        input="this is not json",
        capture_output=True,
        text=True,
        env={"NARRATION_PROBE_LOG": str(log)},
        timeout=30,
    )
    assert done.returncode == 0 and done.stdout == "" and done.stderr == ""
    assert json.loads(log.read_text(encoding="utf-8").splitlines()[0])["event"] == "ran"


def test_a_huge_transcript_is_read_only_at_its_tail(tmp_path):
    filler = [_row("assistant", "old narration " * 50) for _ in range(5000)]  # well over 256 KB
    filler.append(_row("user", "the newest message from him"))
    filler.append(_row("assistant", "the newest narration PROBE-MARKER-3", tool_use=True))
    done, rows = _run(tmp_path, _transcript(tmp_path, filler))
    assert done.returncode == 0
    assert rows[1]["marker_found"] == "PROBE-MARKER-3"
    assert rows[1]["rows_read"] < len(filler)  # it did not read the whole file


def test_the_poll_catches_a_marker_that_arrives_a_little_late_and_says_how_late(tmp_path):
    import time

    transcript = _transcript(tmp_path, [_row("user", "hi"), _row("assistant", "no marker yet")])
    log = tmp_path / "probe.log"
    proc = subprocess.Popen(
        [sys.executable, "-I", str(SCRIPT)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env={"NARRATION_PROBE_LOG": str(log)},
    )
    proc.stdin.write(json.dumps({"tool_name": "Bash", "transcript_path": str(transcript)}))
    proc.stdin.close()
    time.sleep(0.5)  # the harness writes my text a little after the hook started
    with transcript.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(_row("assistant", "late PROBE-MARKER-9", tool_use=True)) + "\n")
    proc.wait(timeout=30)
    read = json.loads(log.read_text(encoding="utf-8").splitlines()[1])
    assert read["marker_found"] == "PROBE-MARKER-9"
    assert read["first_read_found"] is False  # the single-instant read would have missed it
    assert 400 <= read["ms_to_marker"] <= 1500
    assert read["polls"] >= 1


def test_a_marker_that_never_arrives_inside_the_bound_is_logged_as_never(tmp_path):
    transcript = _transcript(tmp_path, [_row("user", "hi"), _row("assistant", "plain narration")])
    done, rows = _run(tmp_path, transcript)
    assert done.returncode == 0
    assert rows[1]["ms_to_marker"] is None
    assert rows[1]["first_read_found"] is False
    assert rows[1]["marker_found"] is None


def test_it_stops_writing_after_forty_runs(tmp_path):
    transcript = _transcript(tmp_path, [_row("user", "hi"), _row("assistant", "n PROBE-MARKER-1")])
    rows: list[dict] = []
    for _ in range(45):
        _done, rows = _run(tmp_path, transcript)
    assert sum(1 for r in rows if r["event"] == "ran") == 40
