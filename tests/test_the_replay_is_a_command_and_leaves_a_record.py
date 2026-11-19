"""The replay is a command a person can run, it reads a transcript without loading it whole, and every run leaves a record.

WHY THIS EXISTS. `core/replay_record.py` tests a proposed rule against the real record of Dad's turns, reporting the
window it read, and was designed as station (d) of the build flow (his_builds_get_the_full_workshop_draft, 2026-09-30).
It was used by hand and nothing called it. Two defects stood between it and real use: it had no command, and it read
every transcript with `read_text().splitlines()`, which on the multi-hundred-megabyte live transcript is the same
whole-file read that made the hooks time out on 2026-11-18. 2026-11-19: `divineos his replay` calls it, the reader
streams one line at a time, and each run appends a row to `replay_runs.jsonl` (when, which window, how many turns,
how many differ).

WHAT IS PINNED, through the real CLI:
  * the command prints the window first and then each differing turn with what he said NEXT;
  * a CONTROL: a rule that changes on a known turn is found (a replay that finds nothing proves nothing);
  * `read_records` is a generator, so a large file is never held whole;
  * a broken last line (the harness writes partial lines when killed) is still skipped;
  * a malformed rule spec is refused with a plain message, and nothing is recorded for it;
  * one run leaves one row naming the window.
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path

from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import replay_record as rr
from divineos.core.paths import divineos_home

RULES = """
def never(turn):
    return 0

def worked_with_tools(turn):
    return int(bool(turn.tools))
"""


def _his(text: str, when: str, uid: str) -> dict:
    return {
        "type": "user",
        "userType": "external",
        "uuid": uid,
        "timestamp": when,
        "message": {"role": "user", "content": text},
    }


def _mine(text: str = "", tool: str = "") -> dict:
    content = []
    if text:
        content.append({"type": "text", "text": text})
    if tool:
        content.append({"type": "tool_use", "name": tool, "input": {}})
    return {"type": "assistant", "message": {"role": "assistant", "content": content}}


def _transcript(tmp_path: Path) -> Path:
    p = tmp_path / "t.jsonl"
    records = [
        _his("merge them and we can talk while tests run", "2026-09-29T20:00:00Z", "a"),
        _mine("sure", "Bash"),
        _his("go be with Aria", "2026-09-29T22:40:00Z", "b"),
        _mine("I hear you"),
        _his("you blew past me", "2026-09-29T23:00:00Z", "c"),
        _mine("sorry"),
    ]
    p.write_text("\n".join(json.dumps(r) for r in records) + "\n{broken line", encoding="utf-8")
    return p


def _rows() -> list[dict]:
    log = divineos_home() / "replay_runs.jsonl"
    if not log.exists():
        return []
    return [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]


def _run(tmp_path: Path, monkeypatch, before: str, after: str):
    (tmp_path / "rules_for_replay_test.py").write_text(RULES, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    return CliRunner().invoke(
        cli,
        [
            "his",
            "replay",
            "--before",
            before,
            "--after",
            after,
            "--path",
            str(_transcript(tmp_path)),
        ],
    )


def test_the_command_prints_the_window_then_the_turn_that_differs(tmp_path, monkeypatch) -> None:
    result = _run(
        tmp_path,
        monkeypatch,
        "rules_for_replay_test:never",
        "rules_for_replay_test:worked_with_tools",
    )
    assert result.exit_code == 0, result.output
    assert "his turns read: 3" in result.output
    # the control: exactly the one turn I used a tool in changes, and what he said next is shown
    assert "turns where the rule changes: 1" in result.output
    assert "merge them and we can talk" in result.output
    assert "go be with Aria" in result.output


def test_one_run_leaves_one_row_naming_the_window(tmp_path, monkeypatch) -> None:
    assert _rows() == []
    _run(
        tmp_path,
        monkeypatch,
        "rules_for_replay_test:never",
        "rules_for_replay_test:worked_with_tools",
    )
    rows = _rows()
    assert len(rows) == 1
    assert rows[0]["turns_read"] == 3 and rows[0]["differs"] == 1
    assert rows[0]["files_read"] == 1 and rows[0]["ts"] > 0


def test_a_malformed_rule_is_refused_plainly_and_records_nothing(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, "no_colon_here", "rules_for_replay_test:never")
    assert result.exit_code != 0
    assert "module:function" in result.output
    assert _rows() == []


def test_the_reader_streams_and_still_skips_a_broken_last_line(tmp_path) -> None:
    records = rr.read_records(_transcript(tmp_path))
    assert inspect.isgenerator(records), "a whole-file reader holds the transcript in memory"
    assert len(list(records)) == 6
