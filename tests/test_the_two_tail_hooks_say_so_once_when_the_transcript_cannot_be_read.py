"""The two advisory hooks that read the transcript tail say, once, when they could not look (2026-12-06).

Aria's "silence is not the same as none": an empty answer must not stand for "I could not look". These run the REAL
hook scripts against a transcript path that exists and cannot be opened (a directory), and against a readable one.
One voice: `lepos-channel-reflect.sh` speaks, `retrieval-tally-check.sh` stays silent on the same file, so one fact is
told once. A hook that treated `None` as an empty list again would fail the first test, which is what stops the old
silence coming back.
"""

import json
import os
import subprocess
from pathlib import Path

import pytest

from tests._bash_resolver import bash_executable

ROOT = Path(__file__).resolve().parents[1]
SAYS = "could not read the transcript"
LEPOS = ROOT / ".claude" / "hooks" / "lepos-channel-reflect.sh"
TALLY = ROOT / ".claude" / "hooks" / "retrieval-tally-check.sh"


def _run(hook: Path, transcript: Path) -> subprocess.CompletedProcess:
    bash = bash_executable()
    if bash is None:
        pytest.fail("no bash could run the hook, so the check tested nothing")
    return subprocess.run(
        [bash, str(hook)],
        input=json.dumps({"transcript_path": str(transcript)}),
        capture_output=True,
        text=True,
        timeout=120,
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
    )


def _readable(tmp_path: Path) -> Path:
    path = tmp_path / "ok.jsonl"
    reply = {
        "type": "assistant",
        "message": {"role": "assistant", "content": [{"type": "text", "text": "hello"}]},
    }
    path.write_text(json.dumps(reply) + "\n", encoding="utf-8")
    return path


def test_the_channel_hook_says_it_could_not_read_a_transcript_that_exists_and_cannot_be_opened(
    tmp_path,
):
    unreadable = tmp_path / "t.jsonl"
    unreadable.mkdir()
    proc = _run(LEPOS, unreadable)
    assert proc.returncode == 0, "an advisory hook must never fail the reply"
    assert SAYS in proc.stdout, "the hook went quiet over a file it could not look at"


def test_the_tally_hook_stays_silent_on_the_same_file_so_it_is_told_once(tmp_path):
    unreadable = tmp_path / "t.jsonl"
    unreadable.mkdir()
    proc = _run(TALLY, unreadable)
    assert proc.returncode == 0
    assert SAYS not in proc.stdout and SAYS not in proc.stderr


def test_neither_hook_speaks_on_a_readable_transcript_or_a_session_with_none_yet(tmp_path):
    for hook in (LEPOS, TALLY):
        assert SAYS not in _run(hook, _readable(tmp_path)).stdout
        assert SAYS not in _run(hook, tmp_path / "not_written_yet.jsonl").stdout
