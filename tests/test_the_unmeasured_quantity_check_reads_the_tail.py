"""The unmeasured-quantity Stop check reads the end of the transcript, never all of it for the last reply.

Draft: docs/drafts/the_unmeasured_quantity_stop_reads_the_tail_not_the_whole_transcript_draft_2026-11-20.md; walk
walk-299725abd0d9. The old whole-file read is kept HERE as the oracle, so the new reader is held to what the old one
answered, including at the window edge (Knuth) and on a long tool-only stretch (Dijkstra). Measured before: 0.7 s and
a 1.8 GB peak per Stop on a 201 MB transcript.

Beside tests/test_stop_checks_read_the_end.py, whose class guard covers the Stop surfaces that run through the router.
This check is a standalone shell hook, which is how it stayed on the whole-file read; the last test here closes that
gap for any core module.
"""

from __future__ import annotations

import json
import re
import tracemalloc
from pathlib import Path

import pytest

from divineos.core import unmeasured_quantity as uq

REPO = Path(__file__).resolve().parents[1]
MB = 1024 * 1024


def _whole_file_oracle(path: Path) -> uq._Turn:
    """The old read_turn, verbatim in behaviour: read everything, walk backward."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    assistant_idx = None
    reply = ""
    for i in range(len(lines) - 1, -1, -1):
        try:
            event = json.loads(lines[i])
        except (ValueError, TypeError):
            continue
        if uq._is_role(event, "assistant"):
            text = uq._text_of(event)
            if text.strip():
                assistant_idx, reply = i, text
                break
    if assistant_idx is None:
        return uq._Turn(readable=False, reason="no assistant reply found in the transcript")
    user_idx = None
    prior = ""
    for j in range(assistant_idx - 1, -1, -1):
        try:
            event = json.loads(lines[j])
        except (ValueError, TypeError):
            continue
        if uq._is_role(event, "user"):
            text = uq._text_of(event)
            if text.strip():
                user_idx, prior = j, text
                break
    tools_ran = False
    seen: list[str] = []
    for k in range((user_idx if user_idx is not None else 0) + 1, assistant_idx + 1):
        try:
            event = json.loads(lines[k])
        except (ValueError, TypeError):
            continue
        if uq._has_tool_use(event):
            tools_ran = True
        output = uq._tool_output_of(event)
        if output:
            seen.append(output)
    return uq._Turn(
        reply=reply, prior_user_text=prior, tools_ran=tools_ran, tool_output="\n".join(seen)
    )


def _user(text: str) -> str:
    return json.dumps({"type": "user", "message": {"role": "user", "content": text}})


def _assistant(text: str) -> str:
    return json.dumps(
        {
            "type": "assistant",
            "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
        }
    )


def _tool_call(name: str = "Bash") -> str:
    block = {"type": "tool_use", "id": "t1", "name": name, "input": {"command": "ls"}}
    return json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [block]}})


def _tool_result(text: str) -> str:
    block = {"type": "tool_result", "tool_use_id": "t1", "content": text}
    return json.dumps({"type": "user", "message": {"role": "user", "content": [block]}})


def _filler(megabytes: float) -> list[str]:
    """Old turns that matter to nobody, to push the answer toward the end of a big file."""
    line = _assistant("old reply " + "x" * 900)
    return [line] * int(megabytes * MB / (len(line) + 1))


def _write(path: Path, lines: list[str], newline: str = "\n") -> Path:
    path.write_bytes((newline.join(lines) + newline).encode("utf-8"))
    return path


def _same(path: Path) -> None:
    old, new = _whole_file_oracle(path), uq.read_turn(path)
    assert (new.readable, new.reason) == (old.readable, old.reason)
    assert new.reply == old.reply
    assert new.prior_user_text == old.prior_user_text
    assert new.tools_ran == old.tools_ran
    assert new.tool_output == old.tool_output


def test_a_small_file_answers_as_before(tmp_path: Path) -> None:
    lines = [_user("count them"), _tool_call(), _tool_result("12 files"), _assistant("12 files")]
    p = _write(tmp_path / "t.jsonl", lines)
    _same(p)
    assert uq.read_turn(p).tools_ran is True


def test_the_answer_in_the_first_window_of_a_big_file_matches(tmp_path: Path) -> None:
    tail = [_user("count them"), _tool_call(), _tool_result("12 files"), _assistant("12 files")]
    _same(_write(tmp_path / "t.jsonl", _filler(3) + tail))


def test_a_long_tool_only_stretch_still_finds_his_message_by_widening(tmp_path: Path) -> None:
    """His last message is further back than the first window: it must widen, never accept a cut range."""
    stretch = [_tool_call(), _tool_result("noise " * 100)] * 3000
    lines = _filler(2) + [_user("the real question")] + stretch + [_assistant("the answer")]
    p = _write(tmp_path / "t.jsonl", lines)
    _same(p)
    assert uq.read_turn(p).prior_user_text == "the real question"


@pytest.mark.parametrize("pad", range(0, 24))
def test_both_sides_of_the_window_edge(tmp_path: Path, pad: int) -> None:
    """Knuth: sweep the user message across the first window's start, one record at a time."""
    near = [_tool_call(), _tool_result("n" * 40_000)]
    lines = (
        _filler(1.5) + [_user("edge question")] + near * (pad + 20) + [_assistant("edge answer")]
    )
    _same(_write(tmp_path / "t.jsonl", lines))


def test_no_assistant_text_is_the_same_named_reason(tmp_path: Path) -> None:
    _same(_write(tmp_path / "t.jsonl", _filler(2) + [_user("hello")]))


def test_no_user_text_anywhere_matches(tmp_path: Path) -> None:
    _same(_write(tmp_path / "t.jsonl", _filler(2) + [_assistant("alone")]))


def test_an_empty_file_and_crlf_match(tmp_path: Path) -> None:
    _same(_write(tmp_path / "e.jsonl", []))
    crlf = _filler(2) + [_user("crlf"), _assistant("crlf reply")]
    _same(_write(tmp_path / "c.jsonl", crlf, newline="\r\n"))


def test_a_missing_file_says_it_could_not_read(tmp_path: Path) -> None:
    turn = uq.read_turn(tmp_path / "nope.jsonl")
    assert turn.readable is False and "could not be read" in turn.reason


def test_the_cost_is_the_tail_not_the_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """On a 60 MB file the answer comes from the first window: a few MB of memory, and read_text is never called."""
    tail = [_user("count them"), _tool_call(), _tool_result("12 files"), _assistant("12 files")]
    p = _write(tmp_path / "big.jsonl", _filler(60) + tail)

    def never(*_a: object, **_k: object) -> str:
        raise AssertionError("read_text was called on the transcript")

    monkeypatch.setattr(Path, "read_text", never)
    tracemalloc.start()
    turn = uq.read_turn(p)
    _cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert turn.reply == "12 files"
    assert peak < 25 * MB, f"peak {peak / MB:.1f} MB: more than the tail was held"


def test_no_core_module_reads_a_whole_transcript_with_read_text() -> None:
    """The class, so the next straggler is caught at commit and not by Dad's stopwatch (Meadows, Dawkins, Foucault).

    A transcript is read through core/operating_loop/transcript_tail.py. A grown transcript is hundreds of MB, and
    read_text on it was measured at a 1.8 GB peak per Stop check."""
    offenders = []
    pattern = re.compile(r"transcript\w*\)?\.read_text\(")
    for path in (REPO / "src" / "divineos").rglob("*.py"):
        if path.name == "transcript_tail.py":
            continue  # the shared reader owns the one deliberate whole-file fallback
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            # room_hold's marker file is NAMED from the transcript path and is a few bytes: not a transcript read.
            if pattern.search(line) and "_held_file(" not in line:
                offenders.append(str(path.relative_to(REPO)))
                break
    assert not offenders, f"whole-transcript read_text in: {offenders}; use tail_windows"
