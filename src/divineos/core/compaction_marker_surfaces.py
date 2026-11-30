"""The refusal and the clear for the compaction marker, as router surfaces.

The rules live in ``divineos.core.compaction_marker`` (the allow-list, the exact command, the boundary ids). This
file only turns the harness's payloads into the arguments those rules take, and says so when it cannot:

  PreToolUse  ``gate_surface``   refuses every tool that is not named while a marker applies to this session.
  PostToolUse ``clear_surface``  clears the marker when the briefing's banner was in the result the reader got.

Payload facts, measured 2026-11-29 by a probe (saved in the shared workbench): after a call the hook is handed
``tool_response`` and NOT ``tool_result``; for Bash the text is ``stdout``; for Read it is ``file.content``; the
command carries the harness prefix ``set -o pipefail;`` (the module strips that one prefix).

A briefing run that outlasts the foreground limit comes back as a background notice with no banner. The notice
names the file the output will be written to; this remembers that path for the briefing command ONLY, and a later
Read of exactly that path with the banner in what it returned clears the marker. Finding the path in the notice is a
spyglass (it points at a file); the decision is still the exact command, the banner, and the path being the same.
"""

from __future__ import annotations

import re
from pathlib import Path

from divineos.core import compaction_marker as cm
from divineos.core.hook_router import SurfaceOutcome

_SLOW_OUTPUT_FILE = "compaction_marker_slow_output_file.txt"
_NOTICE_PATH = re.compile(r"Output is being written to:\s*(\S+)")


def _hud_dir() -> Path:
    from divineos.core import _hud_io

    return Path(_hud_io._get_hud_dir())


def _same_path(text: str) -> str:
    return text.replace("\\", "/")


def _result_text(payload: dict) -> str:
    """The text the reader was handed, from the one key the harness really uses."""
    response = payload.get("tool_response")
    if not isinstance(response, dict):
        return ""
    if payload.get("tool_name") == "Read":
        file = response.get("file")
        return str(file.get("content") or "") if isinstance(file, dict) else ""
    return str(response.get("stdout") or "")


def gate_surface(payload: dict) -> SurfaceOutcome | None:
    """Refuse while a compaction marker applies to this session; say nothing otherwise."""
    try:
        hud = _hud_dir()
        # The second witness: if no hook raised a marker for a compaction that really happened (a start that was
        # missed, a seat without the writer), the transcript says so. It runs BEFORE the decision, since raising it
        # only helps the next check otherwise, and only when no marker stands, so a standing one costs no read. It
        # never invents a compaction: no usable record in the transcript, no marker.
        if not (hud / cm.MARKER_NAME).exists():
            cm.raise_from_transcript(hud, payload)
        allowed, reason = cm.gate_decision(
            hud,
            cm._session_key(payload),
            str(payload.get("tool_name") or ""),
            payload.get("tool_input") or {},
        )
    except Exception as exc:  # noqa: BLE001 -- could not look is reported, never read as no marker
        return SurfaceOutcome(
            name="compaction_marker",
            error=f"cannot read the compaction marker ({type(exc).__name__}: {exc}); allowing and saying so",
        )
    if allowed:
        return None
    return SurfaceOutcome(name="compaction_marker", refused=True, reason=reason, json_deny=True)


def clear_surface(payload: dict) -> SurfaceOutcome | None:
    """After a call: clear the marker only when the briefing's banner reached the reader."""
    tool = str(payload.get("tool_name") or "")
    tool_input = dict(payload.get("tool_input") or {})
    text = _result_text(payload)
    try:
        hud = _hud_dir()
        slow = hud / _SLOW_OUTPUT_FILE
        command = str(tool_input.get("command") or "")
        if tool == "Bash" and cm.is_accepted_command(command) and not cm._BANNER.search(text):
            found = _NOTICE_PATH.search(text)
            if found:
                slow.write_text(_same_path(found.group(1).rstrip(".")), encoding="utf-8")
            return None
        output_file = None
        if tool == "Read" and slow.exists():
            output_file = slow.read_text(encoding="utf-8").strip() or None
            if "file_path" in tool_input:
                tool_input["file_path"] = _same_path(str(tool_input["file_path"]))
        if cm.clear_if_loaded(hud, tool, tool_input, text, call_output_file=output_file):
            slow.unlink(missing_ok=True)
    except Exception as exc:  # noqa: BLE001 -- say so; a marker that stays is the safe direction
        return SurfaceOutcome(
            name="compaction_marker_clear",
            error=f"cannot clear the compaction marker ({type(exc).__name__}: {exc}); it stands",
        )
    return None
