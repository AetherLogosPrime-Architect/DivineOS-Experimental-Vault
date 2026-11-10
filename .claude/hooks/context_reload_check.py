# AGENT_RUNTIME -- not imported by Python in the package. Run by file path from
# .claude/hooks/session-init-once.sh at each prompt, before its marker check.
"""Bring the init roster forward again when the context has grown by a token line.

Dad 2026-11-10: "a retrigger at a token point.. like after 400k tokens.. not a hard block but a
soft block.. it lets you finish what you are currently doing, then it loads it up automatically".
It runs at the prompt boundary, so the turn in progress has already finished; it never blocks.
If the main thread has grown by at least LINE tokens since the last load, it removes this
session's marker so the roster reruns on this very prompt, and records the new mark. A smaller
count than the mark means a compaction happened: the mark resets. An unreadable count changes
nothing and writes a liveness line, because a quiet failure looks like a pass.

Standard library only, like the compaction trigger it reads the same way.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

LINE = 400_000
TAIL_BYTES = 400_000


def decide(total: int, mark: int, line: int = LINE) -> tuple[bool, int]:
    """(reload_now, new_mark). Below the mark is a compaction: reset to 0 without reloading."""
    if total < mark:
        return False, 0
    if total - mark >= line:
        return True, total
    return False, mark


def read_tokens(transcript: Path) -> int | None:
    """Last main-thread assistant usage total (input + cache + output), or None if unreadable.
    Subagent rows have their own small windows and are skipped."""
    try:
        size = transcript.stat().st_size
        with open(transcript, "rb") as fh:
            fh.seek(max(0, size - TAIL_BYTES))
            chunk = fh.read()
    except OSError:
        return None
    for raw in reversed(chunk.split(b"\n")):
        if not raw.strip():
            continue
        try:
            d = json.loads(raw.decode("utf-8", "replace"))
        except ValueError:
            continue
        if d.get("type") != "assistant" or d.get("isSidechain"):
            continue
        u = (d.get("message") or {}).get("usage") or {}
        if not u:
            continue
        total = sum(
            (u.get(k) or 0)
            for k in (
                "input_tokens",
                "cache_read_input_tokens",
                "cache_creation_input_tokens",
                "output_tokens",
            )
        )
        return total or None
    return None


def _log(log: Path | None, reason: str, detail: str) -> None:
    if log is None:
        return
    try:
        log.parent.mkdir(parents=True, exist_ok=True)
        row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "hook": "context_reload_check.py", "reason": reason, "detail": detail}
        with open(log, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except OSError:
        pass


def run(transcript: Path, init_dir: Path, key: str, log: Path | None = None) -> bool:
    total = read_tokens(transcript)
    if total is None:
        _log(log, "reload_sensor_unreadable", f"no token count from {transcript.name}")
        return False
    mark_file = init_dir / f"{key}.tokenmark"
    try:
        mark = int(mark_file.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        mark = 0
    reload_now, new_mark = decide(total, mark)
    if reload_now:
        for suffix in (".done", ".started"):
            (init_dir / f"{key}{suffix}").unlink(missing_ok=True)
    if new_mark != mark or reload_now:
        try:
            init_dir.mkdir(parents=True, exist_ok=True)
            mark_file.write_text(str(new_mark), encoding="utf-8")
        except OSError:
            pass
    return reload_now


def main(argv: list[str]) -> int:
    if len(argv) < 4:
        return 0
    transcript, init_dir, key = Path(argv[1]), Path(argv[2]), argv[3]
    log = Path(argv[4]) if len(argv) > 4 else None
    run(transcript, init_dir, key, log)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
