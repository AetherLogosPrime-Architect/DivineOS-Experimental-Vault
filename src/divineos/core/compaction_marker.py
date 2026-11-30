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

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from divineos.core.operating_loop.transcript_tail import DEFAULT_TAIL_BYTES, read_tail_records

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


def unlock_sentence(marker_path: Path | None = None) -> str:
    """The one sentence that says how to leave when the briefing command cannot. The refusal and the briefing
    command's own failure lines all use this function, so the messages cannot drift apart. When the caller knows
    the marker's real path it is printed, so the way out is right on whichever seat reads it."""
    where = str(marker_path) if marker_path else MARKER_NAME
    return (
        "If that command itself fails or hangs, there is a way out that does not go through this door: Dad, or a "
        f"plain terminal outside the hooks, deletes {where} (the hud directory is the folder that holds the "
        "briefing id)."
    )


def refusal_message(marker_path: Path | None = None) -> str:
    """In my own first person: what happened, the one way through, and what is still open."""
    return (
        "I woke from a compaction and my briefing has not printed to me yet. Until it has, only looking is "
        "open (Read, Grep, Glob, ToolSearch). The one way through is this command, alone, exactly as written, "
        f"with no flags and nothing chained or redirected: {ACCEPTED_COMMAND}. {unlock_sentence(marker_path)}"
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


def canonical_boundary(boundary: str) -> str:
    """One spelling for one instant: UTC, milliseconds, a trailing Z. Boundaries are INSTANTS and are compared as
    such. As bare text, '2026-11-29T17:53:45Z' sorts AFTER '2026-11-29T17:53:45.123Z' (the Z follows the dot), so
    the same moment written without milliseconds re-raised a marker already cleared (Aether, 2026-11-29, with a
    control; reproduced here before the fix). Raises ValueError for anything that is not an ISO timestamp."""
    text = str(boundary or "").strip()
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"not an ISO timestamp: {boundary!r}") from exc
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    moment = moment.astimezone(timezone.utc)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def _cleared_through(hud_dir: Path) -> str:
    try:
        stored = str(
            json.loads((hud_dir / CLEARED_NAME).read_text(encoding="utf-8")).get("boundary") or ""
        )
        return canonical_boundary(stored) if stored else ""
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
    try:
        data["boundary"] = canonical_boundary(data["boundary"])
    except ValueError:
        return "unreadable", {}
    if data["boundary"] <= _cleared_through(hud_dir):
        return "none", {}  # a late second writer for a boundary that is already cleared
    return "ok", data


def write_marker(hud_dir: Path, boundary: str, session_key: str) -> bool:
    """Raise the marker for one compaction. ``boundary`` is the compaction's own id (an ISO timestamp), never an
    mtime. Ignored when that boundary is already cleared, and never lowers a newer marker."""
    hud_dir = Path(hud_dir)
    boundary = canonical_boundary(
        boundary
    )  # raises ValueError: a boundary is an instant, never a string
    if boundary <= _cleared_through(hud_dir):
        return False
    state, current = _read_marker(hud_dir)
    if state == "ok" and current["boundary"] > boundary:
        return False
    _atomic_write(hud_dir / MARKER_NAME, {"boundary": boundary, "session_key": session_key})
    return True


def boundary_from_transcript(
    transcript_path: str | None, tail_bytes: int = DEFAULT_TAIL_BYTES
) -> str | None:
    """The transcript's own latest compaction id: the timestamp of its last ``compact_boundary`` record, read from
    the tail of the file. Every writer takes the boundary from here, so two writers cannot disagree about which
    compaction this is. None when there is no path, no readable file, or no compaction in the tail."""
    if not transcript_path:
        return None
    records, _truncated = read_tail_records(transcript_path, max_bytes=tail_bytes)
    latest = None
    for rec in records:
        if rec.get("type") == "system" and rec.get("subtype") == "compact_boundary":
            raw = rec.get("timestamp")
            if not isinstance(raw, str):
                continue
            try:
                stamp = canonical_boundary(raw)
            except ValueError:
                continue  # a garbled record must not hide a real compaction standing earlier in the file
            if latest is None or stamp > latest:  # the latest INSTANT, not the last line
                latest = stamp
    return latest


def _session_key(payload: dict) -> str:
    """The same key the compaction reset hook computes: the session id, else the first 12 hex characters of the
    sha1 of the transcript path, else the word unknown."""
    session_id = str(payload.get("session_id") or "").strip()
    if session_id:
        return session_id[:40]
    transcript = str(payload.get("transcript_path") or "").strip()
    if transcript:
        return hashlib.sha1(transcript.encode()).hexdigest()[:12]
    return _UNKNOWN_KEY


def raise_from_hook_payload(hud_dir: Path, payload: dict, now_iso: str) -> str:
    """What a SessionStart hook calls with its payload. Raises the marker only on a compaction start. Returns
    ``raised``, ``ignored_source`` or ``already_cleared``, so a caller can log which, and a quiet no-op is never
    mistaken for a failure to look."""
    if payload.get("source") != "compact":
        return "ignored_source"
    try:
        boundary = canonical_boundary(
            boundary_from_transcript(payload.get("transcript_path")) or now_iso
        )
    except ValueError:
        boundary = canonical_boundary(now_iso)
    if write_marker(hud_dir, boundary, _session_key(payload)):
        return "raised"
    return "already_cleared"


def raise_from_transcript(hud_dir: Path, payload: dict) -> str:
    """The second witness, for the gate to call lazily when no marker stands. It re-reads the transcript and raises
    the marker when the latest compaction is newer than the last clear, so a start hook that never ran (or ran and
    failed) does not leave the door open. Returns ``raised``, ``already_cleared`` or ``no_boundary``. It never uses a
    clock of its own: with no compaction record in the transcript there is nothing to witness."""
    try:
        boundary = canonical_boundary(
            boundary_from_transcript(payload.get("transcript_path")) or ""
        )
    except ValueError:
        return "no_boundary"
    if write_marker(hud_dir, boundary, _session_key(payload)):
        return "raised"
    return "already_cleared"


def run_from_payload_text(text: str, hud_dir: Path, now_iso: str) -> str:
    """The text a SessionStart hook pipes in, as the entry point reads it. A payload that cannot be read is
    REPORTED (``unreadable_payload``) and raises nothing: looking failed, which is not the same as no compaction."""
    try:
        payload = json.loads(text or "")
    except ValueError:
        return "unreadable_payload"
    if not isinstance(payload, dict):
        return "unreadable_payload"
    return raise_from_hook_payload(hud_dir, payload, now_iso)


def peek_marker(hud_dir: Path) -> dict:
    """Read-only: does a compaction marker stand in this hud directory? For the OTHER seat (or a plain terminal) to
    notice a lock-in from outside it; a seat cannot notice its own, so no hook of the same seat calls this. It is a
    net under the briefing command's own loud failure line, never a replacement for it. Four named answers and
    nothing else: ``none`` (nothing stands, or what stood is already cleared), ``standing`` (with the boundary and
    session key, so the reader does the age arithmetic), ``unreadable`` (a marker is there and cannot be read: a
    lock-in suspect), ``cannot_look`` (the folder itself could not be read: NOT the same as ``none``). It never
    writes, clears or judges age, and it never prints the file's text. A deletion on the strength of a peek needs
    two peeks some minutes apart showing the SAME boundary still standing."""
    hud_dir = Path(hud_dir)
    if not hud_dir.is_dir():
        return {"state": "cannot_look"}
    state, data = _read_marker(hud_dir)
    if state == "ok":
        return {
            "state": "standing",
            "boundary": data["boundary"],
            "session_key": data["session_key"],
        }
    return {"state": state}


def main(argv: list[str] | None = None) -> int:
    """``python -m divineos.core.compaction_marker`` with the SessionStart payload on stdin. Prints the outcome word
    so the hook can log it. The hud directory is the one the briefing id lives in (``DIVINEOS_HOME`` routes it to a
    throwaway home for a rehearsal). With ``--peek <hud>`` it only reports what stands there and touches nothing."""
    import sys
    from datetime import datetime, timezone

    from divineos.core._hud_io import _get_hud_dir

    args = sys.argv[1:] if argv is None else argv
    if len(args) == 2 and args[0] == "--peek":
        folder = Path(args[1])
        # the answer names the folder it actually opened: a path can be rewritten on its way in (bash turns a
        # leading slash into another folder), and "none" for the wrong folder is a clean zero that agrees with you
        print(json.dumps({"looked_at": str(folder.resolve()), **peek_marker(folder)}))
        return 0

    now = datetime.now(timezone.utc)
    now_iso = now.strftime("%Y-%m-%dT%H:%M:%S.") + f"{now.microsecond // 1000:03d}Z"
    print(run_from_payload_text(sys.stdin.read(), _get_hud_dir(), now_iso))
    return 0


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
            "The compaction marker could not be read, so I treat it as standing. "
            + refusal_message(hud_dir / MARKER_NAME),
        )
    return False, refusal_message(hud_dir / MARKER_NAME)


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


if __name__ == "__main__":
    raise SystemExit(main())
