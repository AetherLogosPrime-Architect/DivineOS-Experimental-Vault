"""Hooks read the last page of a transcript, not the whole book.

m3-discipline-hierarchy.sh scanned the whole transcript for the last user message, then core/m3_discipline
read and split the whole file up to three times to keep a few hundred lines. On a 221 MB transcript that is
seconds per tool call and, by Aria's measurement, about nine times the file in memory. The house already has a
bounded reader (operating_loop/transcript_tail.py: tail_windows, read_tail_records); this makes these two callers
use it, and adds the one question it lacked: the last thing he said.

Walk: walk-ec79ce5ec283. Draft: docs/drafts/hooks_read_the_last_page_not_the_whole_book_draft_2026-11-15.md

Every equality test compares the new path with a copy of the OLD behaviour on the same file, so the claim is
"the same answer", not "a plausible answer".
"""

import json
import tracemalloc
from pathlib import Path

from divineos.core import m3_discipline
from divineos.core.operating_loop.transcript_tail import last_user_text


def _old_recent_tool_uses(path, limit):
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    uses = []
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


def _old_last_user_text(path):
    """A copy of the forward scan that m3-discipline-hierarchy.sh ran, quirks included."""
    last_user = ""
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            try:
                entry = json.loads(line)
            except Exception:
                continue
            if entry.get("type") != "user":
                continue
            content = (entry.get("message") or {}).get("content", [])
            if isinstance(content, list):
                parts = [
                    c.get("text", "")
                    for c in content
                    if isinstance(c, dict) and c.get("type") == "text"
                ]
                if parts:
                    last_user = "\n".join(parts)
            elif isinstance(content, str):
                last_user = content
    return last_user


def _write(path, lines):
    path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    return path


def _user(text, as_list=True):
    content = [{"type": "text", "text": text}] if as_list else text
    return json.dumps({"type": "user", "message": {"content": content}})


def _tool_result():
    return json.dumps(
        {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}}
    )


def _assistant(text="hi"):
    return json.dumps(
        {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}
    )


def _tool_use(name):
    return json.dumps(
        {
            "type": "assistant",
            "message": {"content": [{"type": "tool_use", "name": name, "input": {}}]},
        }
    )


def _padded(lines):
    """Enough bulk that the file is larger than the first tail window, so the tail path is the one exercised."""
    filler = [_assistant("x" * 800) for _ in range(2600)]
    return filler + lines


def test_the_last_user_text_matches_the_old_scan_on_a_small_file(tmp_path):
    p = _write(tmp_path / "t.jsonl", [_user("first"), _assistant(), _user("second"), _assistant()])
    assert last_user_text(p) == _old_last_user_text(p) == "second"


def test_the_last_user_text_matches_the_old_scan_on_a_file_bigger_than_the_first_window(tmp_path):
    p = _write(
        tmp_path / "t.jsonl",
        _padded(
            [_user("old ask")] + [_assistant()] * 5 + [_user("the real last ask"), _assistant()]
        ),
    )
    assert p.stat().st_size > 2_000_000
    assert last_user_text(p) == _old_last_user_text(p) == "the real last ask"


def test_the_last_user_text_is_found_under_thousands_of_tool_results(tmp_path):
    lines = [_user("build the thing")] + [
        _tool_result() if i % 2 else _assistant("y" * 400) for i in range(9000)
    ]
    p = _write(tmp_path / "t.jsonl", lines)
    assert p.stat().st_size > 2_000_000
    assert last_user_text(p) == _old_last_user_text(p) == "build the thing"


def test_old_scan_quirks_are_kept(tmp_path):
    # a string-valued content assigns even when empty; a list with no text part does not assign; junk lines skip
    p = _write(
        tmp_path / "t.jsonl",
        _padded([_user("kept"), "not json", _tool_result(), _user("", as_list=False)]),
    )
    assert last_user_text(p) == _old_last_user_text(p) == ""
    q = _write(tmp_path / "q.jsonl", _padded([_user("kept"), "not json", _tool_result()]))
    assert last_user_text(q) == _old_last_user_text(q) == "kept"


def test_no_user_message_at_all_is_an_empty_string(tmp_path):
    p = _write(tmp_path / "t.jsonl", _padded([_assistant(), _assistant()]))
    assert last_user_text(p) == _old_last_user_text(p) == ""


def test_a_missing_file_is_an_empty_answer_not_a_crash(tmp_path):
    assert last_user_text(tmp_path / "nope.jsonl") == ""


def test_m3_discipline_gives_the_same_tool_uses_from_the_tail(tmp_path):
    lines = _padded([_tool_use("Grep")] + [_assistant()] * 10)
    p = _write(tmp_path / "t.jsonl", lines)
    got = m3_discipline._recent_tool_uses(str(p))
    assert got == _old_recent_tool_uses(p, m3_discipline.TRANSCRIPT_LOOKBACK_ENTRIES)
    assert m3_discipline.has_pattern_lookup(str(p)) is True


def test_m3_discipline_on_a_small_file_still_matches(tmp_path):
    p = _write(tmp_path / "t.jsonl", [_assistant(), _tool_use("Bash"), _assistant()])
    assert m3_discipline._recent_tool_uses(str(p)) == _old_recent_tool_uses(
        p, m3_discipline.TRANSCRIPT_LOOKBACK_ENTRIES
    )


def test_reading_the_tail_of_a_big_file_costs_a_few_megabytes(tmp_path):
    """The cost claim, measured: a 60 MB file, peak extra memory under 20 MB for both questions together."""
    p = tmp_path / "big.jsonl"
    row = _assistant("x" * 500)
    with p.open("w", encoding="utf-8") as f:
        for _ in range(110_000):
            f.write(row + "\n")
        f.write(_user("the last thing he said") + "\n")
        f.write(_tool_use("Edit") + "\n")
    assert p.stat().st_size > 55_000_000
    tracemalloc.start()
    uses = m3_discipline._recent_tool_uses(str(p))
    text = last_user_text(p)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert any(u.get("name") == "Edit" for u in uses) and text == "the last thing he said"
    assert peak < 20_000_000, f"peak {peak} bytes"
