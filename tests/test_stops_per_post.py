"""The stops-per-post counter finds a count we planted, and keeps his words apart from machine notices."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from stops_per_post import count_posts  # noqa: E402


def _user(text: str, ts: str = "2026-11-14T00:00:00Z") -> str:
    return json.dumps({"type": "user", "timestamp": ts, "message": {"content": text}})


def _tool_result() -> str:
    return json.dumps(
        {
            "type": "user",
            "timestamp": "2026-11-14T00:00:01Z",
            "message": {"content": [{"type": "tool_result", "content": "ok"}]},
        }
    )


def test_counts_planted_stops_per_post_and_separates_machine_notices():
    lines = [
        _user("good morning"),  # his post: 3 stops follow
        _tool_result(),  # not a post, not a stop
        _user("Stop hook feedback: one"),
        _user("Stop hook feedback: two"),
        _user("Stop hook feedback: three"),
        _user("hello again"),  # his post: 0 stops
        _user("[SYSTEM NOTIFICATION - NOT USER INPUT] ring"),  # machine: 1 stop
        _user("Stop hook feedback: four", ts="2026-11-14T00:00:09Z"),
        "not json at all",  # skipped, must not crash
    ]
    posts, first_ts, last_ts = count_posts(lines)

    assert [p["stops"] for p in posts] == [3, 0, 1]
    assert [p["machine"] for p in posts] == [False, False, True]
    assert first_ts == "2026-11-14T00:00:00Z"
    assert last_ts == "2026-11-14T00:00:09Z"


def test_a_transcript_with_no_posts_yields_none_rather_than_a_zero():
    posts, _, _ = count_posts([_tool_result()])
    assert posts == []
