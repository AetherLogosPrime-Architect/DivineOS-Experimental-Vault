"""The memory link's last good result, kept so a late lookup is never silence.

Dad, 2026-11-28: "memory is literally everything". The link runs as a child of his table and is killed at 15 s
(`.claude/hooks/dads_table.py`); a killed process cannot print. So the surface keeps its own deadline, measured
from the wrapper's launch (the table counts from launch, and the cold rebuild happens before the surface
starts), and when the lookup cannot finish it shows the last block that did, under the same heading, with a plain
line saying so. This is the net under the saved index (the cure for the slow start), not a replacement for it.
Draft: docs/drafts/memory_link_last_good_result_draft_2026-11-28.md. Walks: walk-197763169974, walk-8c8af2748c3f.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from divineos.core.atomic_io import atomic_write_text
from divineos.core.paths import divineos_home

# The table's own list of headings it shows (dads_table.py RELEVANT_SECTIONS); under any other heading the block
# is filed in the drawer, which I open only by choice. A test fails the day the two differ.
HEADING = "## THE PAST ON THIS (memory link)"
LAUNCH_ENV = "MEMORY_LINK_LAUNCH_MS"

CAP_S = 15.0  # the child's cap in .claude/hooks/dads_table_children.json
MARGIN_S = 2.0  # printing and leaving the process
DEFAULT_LEFT_S = 10.0  # when the launch time is missing or wrong: never unlimited
_LAUNCH_SANITY_S = 120.0  # a launch time further back than this is a wrong value, not a slow start
_MAX_LINES = 6
_MAX_LINE_CHARS = 400  # one giant line must not flood the reply (walk finding)
# A block older than this misleads more than silence would, so it is not carried.
MAX_AGE_S = 86400.0
# The same saved block shown again on back-to-back failures is volume without information (walk finding).
REPEAT_QUIET_S = 300.0

_ABANDONED = False


def path() -> Path:
    return divineos_home() / "memory_link_last_good.json"


def fallback_log() -> Path:
    return divineos_home() / "memory_link_fallbacks.jsonl"


def seconds_left(launch_ms: str | None, now: float | None = None) -> float:
    """What is left of the cap, from the wrapper's launch time. A missing or implausible value gives the fixed
    default, so a broken launch stamp can never turn into no deadline."""
    now = time.time() if now is None else now
    try:
        launched = int(str(launch_ms).strip()) / 1000.0
    except (TypeError, ValueError):
        return DEFAULT_LEFT_S
    elapsed = now - launched
    if launched <= 0 or elapsed < 0 or elapsed > _LAUNCH_SANITY_S:
        return DEFAULT_LEFT_S
    return CAP_S - elapsed - MARGIN_S


def _write(record: dict) -> None:
    target = path()
    target.parent.mkdir(parents=True, exist_ok=True)
    atomic_write_text(target, json.dumps(record), per_process=True)


def save(text: str, for_prompt: str, now: float | None = None) -> None:
    """Keep this block as the last good one. An empty block never replaces a good one.

    Raises OSError if the disk refuses; the caller decides that a block already found is never lost to it."""
    if not (text or "").strip():
        return
    _write(
        {
            "text": text,
            "made_at": time.time() if now is None else now,
            "for_prompt": (for_prompt or "")[:80],
        }
    )


def load() -> dict | None:
    """The saved block, or None for missing, half-written or foreign content. Never raises."""
    try:
        record = json.loads(path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(record, dict):
        return None
    text = record.get("text")
    made_at = record.get("made_at")
    if not isinstance(text, str) or not text.strip() or not isinstance(made_at, (int, float)):
        return None
    return record


def _age(seconds: float) -> str:
    if seconds < 60:
        return "under a minute"
    minutes = int(seconds // 60)
    if minutes < 120:
        return f"{minutes} minute{'s' if minutes != 1 else ''}"
    return f"{minutes // 60} hours"


def fallback_block(reason: str, now: float | None = None) -> str:
    """What to show when the new lookup could not finish: the last good block, kept short, with a plain line.

    The same saved block already shown in the last few minutes is not printed again, only the plain notice."""
    now = time.time() if now is None else now
    saved = load()
    if saved is None:
        return (
            f"{HEADING}\n(The memory lookup did not finish: {reason}. There is no earlier lookup to carry, so "
            "nothing from the past is shown for this message.)"
        )
    since = now - saved["made_at"]
    if since > MAX_AGE_S:
        return (
            f"{HEADING}\n(My memory lookup did not finish: {reason}. The last good one is more than a day old, "
            "so I am not carrying it: nothing recent from the past is shown for this message.)"
        )
    age = _age(since)
    shown_at = saved.get("shown_at")
    if isinstance(shown_at, (int, float)) and 0 <= now - shown_at < REPEAT_QUIET_S:
        return (
            f"{HEADING}\n(My memory lookup was late again: {reason}. The last good one, {age} old, was "
            "already shown a moment ago, so it is not repeated.)"
        )
    body = [line[:_MAX_LINE_CHARS] for line in saved["text"].splitlines() if line.strip()]
    body = [line for line in body if line.strip() != HEADING]
    shown = "\n".join(body[:_MAX_LINES])
    gist = str(saved.get("for_prompt") or "").strip()
    topic = f' ("{gist}")' if gist else ""
    try:
        _write({**saved, "shown_at": now})
    except OSError:
        pass  # fail-soft: the only cost is that the next failure may show the same lines again
    return (
        f"{HEADING}\n(My memory lookup was late this time: {reason}. So this is the last good one I have, "
        f"{age} old, and it was for a different message{topic}, so it may not bear on this one.)\n{shown}"
    )


def log_fallback(
    reason: str, waited_s: float, had_last_good: bool, now: float | None = None
) -> None:
    """One line per fallback, so how often the net fires is counted and not guessed. Never raises."""
    try:
        target = fallback_log()
        target.parent.mkdir(parents=True, exist_ok=True)
        row = {
            "ts": time.time() if now is None else now,
            "reason": reason,
            "waited_s": round(waited_s, 2),
            "had_last_good": had_last_good,
        }
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except OSError:
        pass  # fail-soft: the count is a convenience; the block itself has already been decided


def mark_abandoned() -> None:
    """A lookup thread is still running that nobody will wait for; the wrapper may leave at once."""
    global _ABANDONED
    _ABANDONED = True


def abandoned() -> bool:
    return _ABANDONED


def _reset_for_tests() -> None:
    global _ABANDONED
    _ABANDONED = False
