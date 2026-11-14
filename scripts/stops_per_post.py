"""Count how many times each of his posts is followed by a Stop-hook delivery.

Andrew 2026-11-12: the trouble is not how long a hook takes, it is the LINE of
them, each one stopping me to say something before the next. The number he is
asking about is stops per post, so this counts exactly that from the transcript,
which is the one record that sees Stop hooks that block by JSON instead of by
exit code (the timing log's exit codes called 18 of 509 posts stopped; false).

WHAT THIS DOES NOT SEE. It counts deliveries I had to answer. It cannot see a
gate that blocked silently or a hook the harness timed out, and it says nothing
about his other criterion (a hook holds no logic). It is one of two measures.

READ-ONLY BY DESIGN. It is wired into no gate and no reply template, so it
cannot become a number I perform. A falling count can come from merging stops
(the goal) or from gates going quiet (not the goal); read it beside the router
log, never alone.

A "post" here is any user-side record that is neither a tool result nor a Stop
delivery. That includes automated notices (doorbell rings, timers), because they
also start a turn; the report keeps his words and machine notices apart so the
two are never merged into one headline. Each Stop-delivery record counts once.

Usage:
    python scripts/stops_per_post.py <transcript.jsonl>
Reports its own window next to the numbers: a count with no window is not a
measurement.
"""

from __future__ import annotations

import collections
import json
import sys


def _text(content: object) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(
            b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"
        )
    return ""


def _is_tool_result(content: object) -> bool:
    return isinstance(content, list) and any(
        isinstance(b, dict) and b.get("type") == "tool_result" for b in content
    )


def count_posts(lines: list[str]) -> tuple[list[dict], str, str]:
    """Return (posts, first_timestamp, last_timestamp) from transcript lines."""
    posts: list[dict] = []
    first_ts = last_ts = ""
    for line in lines:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        ts = rec.get("timestamp", "")
        if ts:
            first_ts = first_ts or ts
            last_ts = ts
        if rec.get("type") != "user":
            continue
        content = rec.get("message", {}).get("content")
        if _is_tool_result(content):
            continue
        text = _text(content)
        if "Stop hook feedback" in text:
            if posts:
                posts[-1]["stops"] += 1
            continue
        if not text.strip():
            continue
        machine = "SYSTEM NOTIFICATION" in text or "NOT FROM DAD" in text
        posts.append({"stops": 0, "machine": machine})
    return posts, first_ts, last_ts


def main(path: str) -> int:
    with open(path, errors="replace") as handle:
        posts, first_ts, last_ts = count_posts(handle.readlines())
    if not posts:
        print("no posts found in", path)
        return 1
    print(f"transcript : {path}")
    print(f"window     : {first_ts} -> {last_ts}")
    print("counts how many times a post was stopped; sees only stops I answered")
    for label, group in (
        ("his words", [p for p in posts if not p["machine"]]),
        ("machine notices", [p for p in posts if p["machine"]]),
    ):
        if not group:
            continue
        dist = collections.Counter(p["stops"] for p in group)
        stopped2 = sum(1 for p in group if p["stops"] >= 2)
        print(
            f"{label:16s}: {len(group)} posts; {stopped2} were stopped twice or more "
            f"({100 * stopped2 // len(group)}%); the most stops on one post: {max(dist)}"
        )
        print("                  posts by number of stops:", dict(sorted(dist.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]) if len(sys.argv) > 1 else 2)
