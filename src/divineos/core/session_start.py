"""OS-native SessionStart orchestrator.

Andrew named the failure 2026-05-14 night: load-briefing.sh was a
197-line hook with the OS's session-init logic embedded inside —
checkpoint-counter reset, idempotency-marker clearing, engagement-
marker clearing, session-plan clearing, briefing+hud rendering,
payload size-shaping, diagnostic logging. All of it.

This module is the OS-native session-start orchestrator. Two
callable functions:

- ``reset_session_state()`` — clears the per-session counters,
  the auto-session-end emitted marker, the engagement marker, and
  the stale session plan. Pure side-effect on disk state.
- ``render_session_start_context()`` — returns the wrapped
  ``additionalContext`` string with size-aware fallback. The
  briefing + HUD content + enforcement prose, ready to inject.

The hook becomes a thin doorman that calls these two functions
and emits the JSON output.

## OS-portable

Any agent harness can call ``reset_session_state()`` at session
boundaries and ``render_session_start_context()`` to produce the
session-start banner. The Claude Code SessionStart hook is one
possible caller; absence of the hook does not break the OS's
ability to reset state or render the banner.
"""

from __future__ import annotations

# Module-level guardrail marker — Aletheia Finding 48 class-fix
# 2026-05-14. CI test (tests/test_guardrail_marker_consistency.py)
# walks src/ and asserts every file with this marker set to True is
# listed in scripts/guardrail_files.txt. Prevents the next refactor
# from silently removing self-enforcement code from multi-party review.
__guardrail_required__ = True

import hashlib
import json
import os
import re
import subprocess
import time
from pathlib import Path
from typing import Any
from divineos.core.paths import divineos_home

_CHECKPOINT_STATE = divineos_home() / "checkpoint_state.json"
_AUTO_SESSION_END_MARKER = divineos_home() / "auto_session_end_emitted"
_SESSION_START_LOG = divineos_home() / "session_start_log.jsonl"

# Default size threshold for the full-context injection. Claude Code
# may silently drop additionalContext above this; falling back to a
# short nudge ensures the agent at least sees the directive.
_SIZE_THRESHOLD = 15000

# The enforcement wrapper that goes around briefing + hud at injection
# time. This is OS-level content (the discipline the OS is enforcing
# at session start), not Claude-Code-specific text.
_FULL_PREFIX = """=== DIVINEOS SESSION START ===

STOP. Before doing ANY work, you must:
1. Read your briefing and HUD below completely.
2. Tell the user what you learned from your lessons and warnings.
3. Set a goal with 'divineos goal add' for whatever the user asks you to do.
4. Use 'divineos log' to record corrections, decisions, and important moments during work.
5. If the user corrects you, log it with 'divineos learn'.

This is your operating system. You live in it. It is not decoration."""

_FULL_SUFFIX = "=== END SESSION START ==="

_NUDGE_TEMPLATE = """=== DIVINEOS SESSION START ===

Your briefing is available but too large to auto-inject here ({payload_bytes} bytes, threshold {threshold}).

STOP. Before doing ANY work, run:

    divineos briefing

Then read it, tell the user what you learned, and set a goal with 'divineos goal add'.

This is your operating system. You live in it. It is not decoration.

=== END SESSION START ==="""

# Block-marker filename at the checkout root. Written when data-home
# ownership verification fails at session start; read by the pre-tool-use
# gate to refuse substrate access until the operator resolves the
# mismatch. Filename kept at the checkout root (not under divineos_home())
# so the marker survives when the data-home routing itself is the failure
# — writing to divineos_home() during a routing failure would land the
# marker in the WRONG home and defeat the whole point.
_SESSION_BLOCK_MARKER_NAME = ".divineos_session_block"

_OWNERSHIP_ERROR_BANNER = """=== DIVINEOS SESSION START — BLOCKED ===

STOP. Data-home ownership mismatch detected at session start:

{error}

Every substrate write this session would land in the wrong home. The
pre-tool-use gate has been armed to refuse tool use until this is
resolved (block marker: {marker}).

To recover:
  1. Verify the running checkout is the one you intended.
  2. Fix the .divineos_data_home marker at the checkout root to point at
     YOUR data-home, or remove the marker to fall through to the default.
  3. Restart the session — session-start will re-run the check and clear
     the block marker automatically on success.

=== END SESSION START — BLOCKED ==="""


def _session_block_marker_path():
    """Return the checkout-rooted path to the session-block marker.

    Uses data_home_ownership._checkout_root to resolve the checkout root
    (the same resolver preflight uses), so the marker lands at the same
    root the pre-tool-use gate will search from. Returns None on any
    import or resolution failure — callers must handle None as
    "cannot enforce the block-marker layer this run."
    """
    try:
        from divineos.core.data_home_ownership import _checkout_root

        return _checkout_root() / _SESSION_BLOCK_MARKER_NAME
    except (ImportError, OSError, ValueError):
        return None


def _write_session_block(message: str) -> None:
    """Write the session-block marker with the ownership-mismatch message.

    The message is stored so the pre-tool-use gate can display the exact
    recovery text to the operator on every subsequent tool call until the
    block clears. Fail-soft: if the marker can't be written (permissions,
    disk full), session start still returns the error banner, but the
    per-tool gate cannot enforce — the banner is the last-line defense.
    """
    marker = _session_block_marker_path()
    if marker is None:
        return
    try:
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(message, encoding="utf-8")
    except OSError:
        pass


def _clear_session_block() -> None:
    """Delete the session-block marker if it exists.

    Called on successful ownership verification so a stale marker from a
    prior mismatched session doesn't linger and block a now-correct
    session. Fail-soft on I/O error.
    """
    marker = _session_block_marker_path()
    if marker is None:
        return
    try:
        if marker.exists():
            marker.unlink()
    except OSError:
        pass


def verify_session_ownership() -> str | None:
    """Verify data-home ownership at session start.

    Root-cause fix for the 2026-07-07 identity-crossing incident: the
    ownership check in data_home_ownership.py existed and was correct,
    but was wired only into preflight — a discipline-not-enforcement step.
    A misconfigured .divineos_data_home marker silently routed an entire
    session to another agent's data-home without the check ever firing.

    This function runs the same verify_data_home_ownership() at SessionStart
    (called automatically by Claude Code's SessionStart hook via
    run_session_start), so the check fires on every session without
    operator memory.

    Return contract:
      - None on success. Any stale block marker is cleared.
      - str on mismatch: the error message from DataHomeOwnershipError,
        also written to the block marker for the pre-tool-use gate to
        display and enforce against.

    Deliberately NOT fail-soft on DataHomeOwnershipError — that's the
    exact failure this check exists to catch. Fail-soft only on
    ImportError (bootstrap safety when data_home_ownership isn't yet
    on the import path — e.g. partial install).
    """
    try:
        from divineos.core.data_home_ownership import (
            DataHomeOwnershipError,
            verify_data_home_ownership,
        )
    except ImportError:
        return None

    try:
        verify_data_home_ownership()
    except DataHomeOwnershipError as exc:
        message = str(exc)
        _write_session_block(message)
        return message

    _clear_session_block()
    return None


def reset_session_state() -> None:
    """Reset per-session counters and clear stale markers.

    Called at SessionStart. All side effects are on disk state in
    ``~/.divineos/`` (checkpoint_state.json, auto_session_end_emitted)
    and via OS modules (engagement marker, session plan). Fail-soft
    on every operation so a single failure does not block the rest.
    """
    try:
        divineos_home().mkdir(exist_ok=True)
    except OSError:
        return

    # Reset per-session checkpoint counters
    try:
        state = {
            "edits": 0,
            "tool_calls": 0,
            "last_checkpoint": 0,
            "checkpoints_run": 0,
            "session_start": time.time(),
            "writes_since_consolidation": 0,
        }
        _CHECKPOINT_STATE.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except OSError:
        pass

    # Clear the consolidation idempotency marker (one extract per session)
    if _AUTO_SESSION_END_MARKER.exists():
        try:
            _AUTO_SESSION_END_MARKER.unlink()
        except OSError:
            pass

    # Clear the engagement marker — new Claude Code session = fresh
    # context needing re-engagement before editing.
    try:
        from divineos.core.hud_handoff import clear_engagement

        clear_engagement()
    except Exception:  # noqa: BLE001 — fail-soft per session-init discipline
        pass

    # Clear any stale session plan from a prior session.
    try:
        from divineos.core.hud_state import clear_session_plan

        clear_session_plan()
    except Exception:  # noqa: BLE001
        pass

    # Re-arm the context governor: a new session means the weave that ran last
    # session no longer counts, so the consolidation marker is cleared and the
    # warn/block band can fire again as this session's context grows
    # (prereg-9b958c6493f3).
    try:
        from divineos.core.context_governor import clear_consolidated

        clear_consolidated()
    except Exception:  # noqa: BLE001
        pass


_FULL_BRIEFING_TIMEOUT = 60
_HUD_KEEP = ("Handoff from Last Session", "OS Engagement")


def _run_full_briefing() -> str:
    """The briefing I would get by running it by hand: the same command, so there is one briefing and not
    two renderers that drift apart. Dad 2026-11-11: the compact one was made when the briefing fired near
    every turn and became wallpaper; it fires twice a session now, so it should be the whole one.

    Running it marks the briefing loaded and prints its id into the text, which is what lets the gate's
    "prove you still hold it" check work from an injection (render_session_start_context undoes the
    marker if the text never goes in). Returns "" if the command fails or times out."""
    try:
        result = subprocess.run(
            ["divineos", "briefing"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=_FULL_BRIEFING_TIMEOUT,
            check=False,
        )
    except Exception:  # noqa: BLE001 - a failed briefing must not break session start
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def _keep_hud_sections(hud_text: str) -> str:
    """Only the HUD sections the briefing does not carry: the handoff from my last session and the
    engagement counter. The rest of the HUD runs to 17 KB (loadout, every goal, self-model) and on its own
    pushes the payload over the platform limit, which is why starts have been nudges (walk-c055846907b5)."""
    kept: list[str] = []
    for block in re.split(r"(?m)^(?=# )", hud_text):
        head = block.splitlines()[0] if block.strip() else ""
        if head.startswith("# ") and head[2:].strip() in _HUD_KEEP:
            kept.append(block.strip("= \n"))
    return "\n\n".join(kept)


def render_briefing_and_hud() -> tuple[str, str]:
    """The full default briefing plus the two HUD sections it lacks. Returns (briefing_text, hud_text).
    If the full briefing cannot run, the compact one is used and its first line says so. Either may be
    empty on failure (fail-soft)."""
    briefing_text = _run_full_briefing()
    if not briefing_text:
        try:
            from divineos.core.mini_briefing import render_mini_briefing

            mini = render_mini_briefing()
            briefing_text = (
                "[The full briefing could not run at this start, so this is the compact one. "
                "Run `divineos briefing` for the whole.]\n\n" + mini
                if mini
                else ""
            )
        except Exception:  # noqa: BLE001
            briefing_text = ""

    hud_text = ""
    try:
        result = subprocess.run(
            ["divineos", "hud", "--brief"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            check=False,
        )
        if result.returncode == 0:
            hud_text = _keep_hud_sections(result.stdout)
    except Exception:  # noqa: BLE001
        hud_text = ""

    return briefing_text, hud_text


def render_session_start_context(
    size_threshold: int = _SIZE_THRESHOLD,
) -> tuple[str, dict[str, Any]]:
    """Build the additionalContext string for SessionStart.

    Returns (context_text, diagnostics_dict). The diagnostics dict
    has keys: outcome (injected_full | injected_nudge | empty_briefing),
    payload_bytes, briefing_bytes, hud_bytes. Caller can log the
    diagnostics to ``session_start_log.jsonl`` via ``log_session_start``.

    Size-aware fallback: if the full wrapped context exceeds
    ``size_threshold`` bytes (Claude Code may silently drop oversized
    additionalContext), returns a short nudge instead.
    """
    briefing, hud = render_briefing_and_hud()

    if not briefing:
        return "", {
            "outcome": "empty_briefing",
            "payload_bytes": 0,
            "briefing_bytes": 0,
            "hud_bytes": len(hud.encode("utf-8")),
            "hud_included": False,
            "briefing_id_hash8": "",
        }

    context, diagnostics = _assemble(briefing, hud, size_threshold)
    if diagnostics["outcome"] == "injected_nudge":
        # The briefing command marked the briefing loaded when it ran; the text is not going in, so the
        # gate must keep requiring me to run it (walk-c055846907b5, Schneier).
        _clear_briefing_marker()
    return context, diagnostics


def _utf8_len(text: str) -> int:
    return len(text.encode("utf-8"))


def _briefing_id_hash8(briefing: str) -> str:
    """A short hash of the id the briefing minted, for comparing a recited id; the id itself is never
    logged, since the gate stores only its hash so that it cannot be looked up."""
    found = re.search(r"BRIEFING-ID: ([0-9a-f]{32})", briefing)
    return hashlib.sha256(found.group(1).encode("utf-8")).hexdigest()[:8] if found else ""


def _assemble(briefing: str, hud: str, threshold: int) -> tuple[str, dict[str, Any]]:
    """Pure: the briefing is whole or it is not injected; the HUD sections go in only if they fit.

    Measured in UTF-8 bytes, because the limit is in bytes and the briefing carries multibyte characters.
    The first line names the route, so a degraded start is visible in the room and not only in a log."""

    def build(with_hud: bool) -> str:
        if with_hud and hud:
            route = f"=== ROUTE: the full briefing ({_utf8_len(briefing)} bytes) and the HUD sections it lacks ==="
            parts = f"--- BRIEFING ---\n{briefing}\n\n--- HUD (handoff and engagement) ---\n{hud}"
        else:
            why = "it would overflow the limit" if hud else "there was none to show"
            route = (
                f"=== ROUTE: the full briefing ({_utf8_len(briefing)} bytes); HUD omitted, {why}; "
                "run `divineos hud --brief` for it ==="
            )
            parts = f"--- BRIEFING ---\n{briefing}"
        return f"{_FULL_PREFIX}\n\n{route}\n\n{parts}\n\n{_FULL_SUFFIX}"

    with_hud = build(True)
    without_hud = build(False)
    briefing_bytes = _utf8_len(briefing)
    hud_bytes = _utf8_len(hud)
    id_hash = _briefing_id_hash8(briefing)

    for text, included in ((with_hud, True), (without_hud, False)):
        if included and not hud:
            continue
        if _utf8_len(text) <= threshold:
            return text, {
                "outcome": "injected_full",
                "payload_bytes": _utf8_len(text),
                "briefing_bytes": briefing_bytes,
                "hud_bytes": hud_bytes,
                "hud_included": included,
                "briefing_id_hash8": id_hash,
            }

    over = _utf8_len(without_hud)
    return _NUDGE_TEMPLATE.format(payload_bytes=over, threshold=threshold), {
        "outcome": "injected_nudge",
        "payload_bytes": over,
        "briefing_bytes": briefing_bytes,
        "hud_bytes": hud_bytes,
        "hud_included": False,
        "briefing_id_hash8": id_hash,
    }


def _briefing_marker_path() -> Path | None:
    """The marker file the briefing command writes and the gate reads."""
    try:
        from divineos.core._hud_io import _get_hud_dir

        return _get_hud_dir() / ".briefing_loaded"
    except Exception:  # noqa: BLE001 - nothing to clear if the HUD dir cannot be resolved
        return None


def _clear_briefing_marker() -> None:
    path = _briefing_marker_path()
    if path is None:
        return
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass


def log_session_start(diagnostics: dict[str, Any]) -> None:
    """Append a session-start diagnostic entry to the log.

    Diagnostics dict comes from ``render_session_start_context``.
    Fail-soft on I/O error."""
    try:
        _SESSION_START_LOG.parent.mkdir(parents=True, exist_ok=True)
    except OSError:
        return
    entry = {
        "ts": time.time(),
        "outcome": diagnostics.get("outcome", ""),
        "payload_bytes": int(diagnostics.get("payload_bytes", 0) or 0),
        "briefing_bytes": int(diagnostics.get("briefing_bytes", 0) or 0),
        "hud_bytes": int(diagnostics.get("hud_bytes", 0) or 0),
        "hud_included": bool(diagnostics.get("hud_included", False)),
        "briefing_id_hash8": str(diagnostics.get("briefing_id_hash8", "") or ""),
        "cwd": os.getcwd(),
        "worktree": os.environ.get("CLAUDE_WORKTREE_NAME", ""),
    }
    try:
        with open(_SESSION_START_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except OSError:
        pass


def run_session_start() -> str:
    """Full SessionStart pipeline: reset state, render context, log
    diagnostics. Returns the additionalContext string (may be empty).
    Convenience function for hook callers."""
    reset_session_state()
    context, diagnostics = render_session_start_context()
    log_session_start(diagnostics)
    return context


__all__ = [
    "log_session_start",
    "render_briefing_and_hud",
    "render_session_start_context",
    "reset_session_state",
    "run_session_start",
]
