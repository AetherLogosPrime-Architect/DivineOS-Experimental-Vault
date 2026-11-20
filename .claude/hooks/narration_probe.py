#!/usr/bin/env python3
"""A log-only PreToolUse probe: is my narration already in the transcript when a hook runs?

INTENTIONALLY UNWIRED in settings.json (2026-11-19): registered only in the ignored settings.local.json for
the length of one measurement, then removed. prereg-e3003c11d8a4, walk-251aadcc2b57, draft
docs/drafts/the_pre_reply_read_facts_and_past_words_half_draft_2026-11-19.md (unknown U1).

What the walk made it (every line below is one of the nine findings):
- Prints NOTHING to either stream, ever. Anything it said would become a record in the transcript it reads.
- Writes a "ran" line first, before reading anything. A missing "ran" line means the probe was dead and the
  row is void, never "lag".
- Reads only the last 256 KB of the transcript (it is hundreds of megabytes).
- Logs a CONTROL (the newest message from Dad, found by its first words), so a missing marker with the
  control found means lag and a missing control means a dead instrument.
- Keeps a hash and the last 80 characters of what it read, never the text; stops after 40 runs.
- Fails open: every error is swallowed and the exit code is 0, so no tool call is ever blocked.

Removal: delete this file and the one entry in .claude/settings.local.json that names it.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time

LOG = os.environ.get("NARRATION_PROBE_LOG") or os.path.expanduser("~/.divineos/narration_probe.log")
MAX_RUNS = 40
TAIL_BYTES = 256 * 1024
POLL_MS = 1500
POLL_STEP_MS = 100
MARKER = re.compile(r"PROBE-MARKER-\d+")


def _append(row: dict) -> None:
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=True) + "\n")


def _runs_so_far() -> int:
    try:
        with open(LOG, encoding="utf-8") as fh:
            return sum(1 for line in fh if '"event": "ran"' in line)
    except OSError:
        return 0


def _tail_rows(path: str) -> list[dict]:
    size = os.path.getsize(path)
    with open(path, "rb") as fh:
        fh.seek(max(0, size - TAIL_BYTES))
        raw = fh.read()
    lines = raw.split(b"\n")
    if size > TAIL_BYTES:
        lines = lines[1:]  # the first line was cut in half by the seek
    rows: list[dict] = []
    for line in lines:
        try:
            rows.append(json.loads(line.decode("utf-8")))
        except (ValueError, UnicodeDecodeError):
            continue
    return rows


def _text_blocks(row: dict) -> list[str]:
    content = (row.get("message") or {}).get("content")
    if isinstance(content, str):
        return [content]
    return [
        b.get("text", "")
        for b in (content or [])
        if isinstance(b, dict) and b.get("type") == "text" and b.get("text")
    ]


def _is_tool_result(row: dict) -> bool:
    content = (row.get("message") or {}).get("content")
    return (
        isinstance(content, list)
        and bool(content)
        and all(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)
    )


def main() -> None:
    runs = _runs_so_far()
    if runs >= MAX_RUNS:
        return
    started = time.time()
    _append({"event": "ran", "n": runs + 1, "ts": round(started, 3)})

    data = json.loads(sys.stdin.read() or "{}")
    path = data.get("transcript_path") or ""
    row: dict = {"event": "read", "n": runs + 1, "tool": data.get("tool_name", "")}
    if not path or not os.path.exists(path):
        row["reason"] = "no transcript path or file"
        _append(row)
        return
    # THE POLL (walk-ccfb610e6c03, prereg for the bounded poll): the first reading is the same single
    # instant as before, kept so the two measures can be compared; then it looks again every 100 ms, up to
    # 1.5 s, until a marker appears. ms_to_marker is the time until THIS read first saw any marker.
    mine: list[dict] = []
    rows: list[dict] = []
    first_read_found = False
    ms_to_marker = None
    polls = 0
    while True:
        rows = _tail_rows(path)
        # My text since the last record the HARNESS wrote (a tool result or his message): a text and its
        # tool call can be separate assistant records, so reading only the last one hid the narration
        # (first live run, 2026-11-19: text_len 0 on a call that followed a marker sentence).
        mine = []
        for r in reversed(rows):
            if r.get("type") == "user":
                break
            if r.get("type") == "assistant":
                mine.append(r)
        mine.reverse()
        text_now = "\n".join(t for r in mine for t in _text_blocks(r))
        seen = bool(MARKER.search(text_now))
        if polls == 0:
            first_read_found = seen
        if seen:
            ms_to_marker = round((time.time() - started) * 1000, 1)
            break
        if (time.time() - started) * 1000 >= POLL_MS:
            break
        polls += 1
        time.sleep(POLL_STEP_MS / 1000)
    row["probe_version"] = 2
    row["rows_read"] = len(rows)
    row["first_read_found"] = first_read_found
    row["ms_to_marker"] = ms_to_marker
    row["polls"] = polls
    # The control: a record the harness wrote just before this call must be visible, or the probe is
    # blind and the row is void. The newest user-type record of any kind (a tool result counts) is it.
    last_user = next((r for r in reversed(rows) if r.get("type") == "user"), None)
    row["control_user_found"] = last_user is not None
    row["control_is_tool_result"] = bool(last_user and _is_tool_result(last_user))
    if not mine:
        row["reason"] = "no assistant record after the last harness record"
        _append(row)
        return

    text = "\n".join(t for r in mine for t in _text_blocks(r))
    content = [b for r in mine for b in ((r.get("message") or {}).get("content") or [])]
    row["records_of_mine"] = len(mine)
    row["text_len"] = len(text)
    row["tail80"] = text[-80:]
    row["sha"] = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    row["tool_uses_in_that_message"] = sum(
        1 for b in content if isinstance(b, dict) and b.get("type") == "tool_use"
    )
    found = MARKER.findall(text)
    row["marker_found"] = found[-1] if found else None
    row["elapsed_ms"] = round((time.time() - started) * 1000, 1)
    _append(row)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - the probe never blocks a tool call and never speaks
        pass
    sys.exit(0)
