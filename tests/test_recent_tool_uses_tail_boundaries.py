"""_recent_tool_uses now reads from the end of the transcript; these pin that it returns what the old
whole-file read returned at the edges, where a tail window is easiest to get wrong (a closed walk
named these: empty, fewer than the limit, exactly the limit, one more, last lines bigger than the
first window, no final newline, CRLF)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import m3_discipline
from divineos.core.m3_discipline import _recent_tool_uses

LIMIT = m3_discipline.TRANSCRIPT_LOOKBACK_ENTRIES


def _old_read(path: Path, limit: int) -> list[dict]:
    """The function as it was before the change: read everything, keep the last ``limit`` lines."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    uses: list[dict] = []
    for line in lines[-limit:]:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        content = (entry.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for block in content:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                uses.append(block)
    return uses


def _row(i: int, pad: int = 0) -> str:
    block = {"type": "tool_use", "name": f"T{i}", "input": {"pad": "x" * pad}}
    return json.dumps({"type": "assistant", "message": {"content": [block]}})


def _write(path: Path, rows: list[str], *, eol: str = "\n", final_newline: bool = True) -> None:
    text = eol.join(rows) + (eol if final_newline else "")
    path.write_bytes(text.encode("utf-8"))


@pytest.mark.parametrize("count", [0, 1, LIMIT - 1, LIMIT, LIMIT + 1, 3 * LIMIT])
def test_the_edges_of_the_limit_match_a_full_read(tmp_path, count):
    p = tmp_path / "t.jsonl"
    _write(p, [_row(i) for i in range(count)])
    assert _recent_tool_uses(str(p)) == _old_read(p, LIMIT)


def test_last_lines_bigger_than_the_first_window_still_match(tmp_path):
    p = tmp_path / "t.jsonl"
    # 200 lines of about 30 KB: the last 120 are about 3.6 MB, so the 1 MB window must widen.
    _write(p, [_row(i, pad=30_000) for i in range(200)])
    assert p.stat().st_size > 5_000_000
    got = _recent_tool_uses(str(p))
    assert got == _old_read(p, LIMIT)
    assert len(got) == LIMIT


def test_no_final_newline_matches(tmp_path):
    p = tmp_path / "t.jsonl"
    _write(p, [_row(i) for i in range(LIMIT + 10)], final_newline=False)
    assert _recent_tool_uses(str(p)) == _old_read(p, LIMIT)


def test_crlf_line_endings_match(tmp_path):
    p = tmp_path / "t.jsonl"
    _write(p, [_row(i, pad=20_000) for i in range(LIMIT + 40)], eol="\r\n")
    assert p.stat().st_size > 1_000_000
    assert _recent_tool_uses(str(p)) == _old_read(p, LIMIT)


def test_a_missing_file_is_empty_not_an_error(tmp_path):
    assert _recent_tool_uses(str(tmp_path / "nope.jsonl")) == []
