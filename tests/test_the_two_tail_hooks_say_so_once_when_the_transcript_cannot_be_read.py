"""The two advisory hooks that read the transcript tail say, once, when they could not look (2026-12-06).

Aria's "silence is not the same as none": an empty answer must not stand for "I could not look". These run the REAL
hook scripts against a transcript path that exists and cannot be opened (a directory), and against a readable one.
One voice: `lepos-channel-reflect.sh` speaks, `retrieval-tally-check.sh` stays silent on the same file, so one fact is
told once. And the line goes where it is READ: a Stop hook's plain stdout reaches nobody (Aria's second finding), so
the line is staged for the next prompt, where the channel's own render shows it once. A hook that treated `None` as an
empty list again would fail the first test, which is what stops the old silence coming back.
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


def _run(hook: Path, transcript: Path, home: Path) -> subprocess.CompletedProcess:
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
        env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "DIVINEOS_HOME": str(home)},
    )


def _staged(home: Path) -> str:
    note = home / "lepos_channel_unreadable_note.txt"
    return note.read_text(encoding="utf-8") if note.exists() else ""


def _readable(tmp_path: Path) -> Path:
    path = tmp_path / "ok.jsonl"
    reply = {
        "type": "assistant",
        "message": {"role": "assistant", "content": [{"type": "text", "text": "hello"}]},
    }
    path.write_text(json.dumps(reply) + "\n", encoding="utf-8")
    return path


def _unreadable(tmp_path: Path) -> Path:
    path = tmp_path / "t.jsonl"
    path.mkdir()
    return path


def test_the_channel_hook_stages_the_line_for_the_next_prompt_when_it_could_not_read(tmp_path):
    home = tmp_path / "home"
    proc = _run(LEPOS, _unreadable(tmp_path), home)
    assert proc.returncode == 0, "an advisory hook must never fail the reply"
    assert SAYS in _staged(home), "the hook went quiet over a file it could not look at"
    assert SAYS not in proc.stdout, (
        "a Stop hook's plain stdout reaches nobody, so the line must not live there"
    )


def test_the_next_prompt_shows_the_line_once_and_then_nothing(tmp_path, monkeypatch):
    home = tmp_path / "home"
    _run(LEPOS, _unreadable(tmp_path), home)
    monkeypatch.setenv("DIVINEOS_HOME", str(home))
    from divineos.core.lepos_channel_reflect import render_pending_or_empty

    assert SAYS in render_pending_or_empty()
    assert render_pending_or_empty() == "", (
        "it was shown once; it must not linger into a second prompt"
    )


def test_the_same_unreadable_file_on_three_replies_is_one_line_not_three(tmp_path):
    home = tmp_path / "home"
    bad = _unreadable(tmp_path)
    for _ in range(3):
        _run(LEPOS, bad, home)
    assert _staged(home).count(SAYS) == 1


def test_the_tally_hook_stages_nothing_on_the_same_file_so_it_is_told_once(tmp_path):
    home = tmp_path / "home"
    proc = _run(TALLY, _unreadable(tmp_path), home)
    assert proc.returncode == 0
    assert _staged(home) == "" and SAYS not in proc.stdout and SAYS not in proc.stderr


def test_neither_hook_stages_a_line_on_a_readable_transcript_or_a_session_with_none_yet(tmp_path):
    home = tmp_path / "home"
    for hook in (LEPOS, TALLY):
        _run(hook, _readable(tmp_path), home)
        _run(hook, tmp_path / "not_written_yet.jsonl", home)
    assert _staged(home) == ""
