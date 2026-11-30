"""After a compaction, nothing that changes anything passes until the briefing has printed to the reader.

The plan and its walk: docs/drafts/the_briefing_must_print_to_the_reader_after_every_compaction_before_
anything_changes_draft_2026-11-29.md (walk-aa27125b8fda). The tests that pin every rule here are
tests/test_compaction_marker.py, written before this file.

Measured facts this rests on (2026-11-29, a throwaway probe, saved in the shared workbench): the hook that
runs AFTER a Bash call is handed ``tool_response`` with a ``stdout`` string, the briefing banner is inside it
when the briefing was printed, and the command it sees carries the harness's ``set -o pipefail;`` prefix.

This module is pure on purpose: it takes the hud directory and the facts as arguments and calls no hook, so
a test reaches every rule without a subprocess. The hook scripts are thin callers.

THE ALLOW-LIST, NEVER A DENY-LIST. While the marker stands, a tool passes only if it is named here. A tool the
harness adds next year is refused because it is not named, which is the safe direction.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

# One constant for every door (Breaker, walk-aa27125b8fda): the marker gate, the refusal message, the tests and
# his_voice_ends_the_turn all hold THIS string, so a message can never teach a form the gate refuses.
ACCEPTED_COMMAND = "divineos briefing"

MARKER_NAME = "compacted_not_reloaded.json"
CLEARED_NAME = "cleared_through.json"

# The harness puts this in front of a Bash line after the gate has read what was typed. It is the one prefix
# stripped; anything else typed before the command makes it a different command.
_HARNESS_PREFIX = "set -o pipefail;"

_BANNER = re.compile(r"=== BRIEFING-ID: [0-9a-f]{32} ===")

# Tools that only look. Everything not on this list is refused while the marker stands.
_LOOKING_TOOLS = frozenset({"Read", "Grep", "Glob", "ToolSearch"})

_UNKNOWN_KEY = "unknown"


def refusal_message() -> str:
    """In my own first person: what happened, the one way through, and what is still open."""
    return (
        "I woke from a compaction and my briefing has not printed to me yet. Until it has, only looking is "
        "open (Read, Grep, Glob, ToolSearch). The one way through is this command, alone, exactly as written, "
        f"with no flags and nothing chained or redirected: {ACCEPTED_COMMAND}"
    )


def normalize_command(command: str) -> str:
    """The command as it will actually run: trimmed, with the harness's one known prefix removed."""
    text = (command or "").strip()
    if text.startswith(_HARNESS_PREFIX):
        text = text[len(_HARNESS_PREFIX) :].strip()
    return text


def is_accepted_command(command: str) -> bool:
    """True only when the WHOLE normalized string is the accepted command: a chain, a pipe, a redirect, a flag, a
    newline, a backtick or a leading cd all make a different string, so equality is the entire test."""
    return normalize_command(command) == ACCEPTED_COMMAND


def _atomic_write(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.replace(tmp, path)


def _cleared_through(hud_dir: Path) -> str:
    try:
        return str(
            json.loads((hud_dir / CLEARED_NAME).read_text(encoding="utf-8")).get("boundary") or ""
        )
    except (OSError, ValueError, AttributeError):
        return ""


def _read_marker(hud_dir: Path) -> tuple[str, dict]:
    """("none" | "ok" | "unreadable", data). A marker that cannot be read is NOT "none": looking failed and
    nothing was found are different states, and the first must refuse."""
    path = hud_dir / MARKER_NAME
    if not path.exists():
        return "none", {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "unreadable", {}
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("boundary"), str)
        or not isinstance(data.get("session_key"), str)
    ):
        return "unreadable", {}
    if data["boundary"] <= _cleared_through(hud_dir):
        return "none", {}  # a late second writer for a boundary that is already cleared
    return "ok", data


def write_marker(hud_dir: Path, boundary: str, session_key: str) -> bool:
    """Raise the marker for one compaction. ``boundary`` is the compaction's own id (an ISO timestamp), never an
    mtime. Ignored when that boundary is already cleared, and never lowers a newer marker."""
    hud_dir = Path(hud_dir)
    if boundary <= _cleared_through(hud_dir):
        return False
    state, current = _read_marker(hud_dir)
    if state == "ok" and current["boundary"] > boundary:
        return False
    _atomic_write(hud_dir / MARKER_NAME, {"boundary": boundary, "session_key": session_key})
    return True


def _applies_to(marker_key: str, session_key: str) -> bool:
    """The key unknown (the reset hook's fallback when no session id arrives) matches any session and refuses."""
    return marker_key == session_key or _UNKNOWN_KEY in (marker_key, session_key)


def gate_decision(
    hud_dir: Path, session_key: str, tool_name: str, tool_input: dict
) -> tuple[bool, str]:
    """(allowed, reason). Default-deny while a marker applies to this session."""
    hud_dir = Path(hud_dir)
    state, marker = _read_marker(hud_dir)
    if state == "none":
        return True, ""
    if state == "ok" and not _applies_to(marker["session_key"], session_key):
        return True, ""
    if tool_name in _LOOKING_TOOLS:
        return True, ""
    command = str((tool_input or {}).get("command") or "")
    if tool_name == "Bash" and is_accepted_command(command):
        return True, ""
    if state == "unreadable":
        return (
            False,
            f"The compaction marker could not be read, so I treat it as standing. {refusal_message()}",
        )
    return False, refusal_message()


def clear_if_loaded(
    hud_dir: Path,
    tool_name: str,
    tool_input: dict,
    tool_result: str,
    call_output_file: str | None = None,
) -> bool:
    """Clear the marker only when all three are true: the right tool, the exact command, and the banner in the
    result the reader was handed. The one other route is a Read of the very output file of a slow call, with the
    banner in the text that Read returned. A banner anywhere else clears nothing."""
    hud_dir = Path(hud_dir)
    state, marker = _read_marker(hud_dir)
    if state == "none":
        return False
    if not _BANNER.search(tool_result or ""):
        return False
    tool_input = tool_input or {}
    by_command = tool_name == "Bash" and is_accepted_command(str(tool_input.get("command") or ""))
    by_output_file = (
        tool_name == "Read"
        and call_output_file is not None
        and str(tool_input.get("file_path") or "") == call_output_file
    )
    if not (by_command or by_output_file):
        return False
    if state == "ok":
        _atomic_write(
            hud_dir / CLEARED_NAME, {"boundary": max(marker["boundary"], _cleared_through(hud_dir))}
        )
    try:
        (hud_dir / MARKER_NAME).unlink()
    except OSError:
        return False
    return True
