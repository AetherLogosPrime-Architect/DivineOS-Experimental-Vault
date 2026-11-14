"""Regression-pin tests for OS-native SessionStart orchestrator.

Andrew 2026-05-14 night: load-briefing.sh was a 197-line bash hook
with session-state reset, briefing rendering, payload shaping, and
diagnostic logging all embedded. session_start is the OS-native
replacement; the hook is now a thin doorman.
"""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

from divineos.core.session_start import (
    log_session_start,
    render_session_start_context,
    reset_session_state,
)


def test_reset_session_state_creates_checkpoint_file(tmp_path: Path) -> None:
    """reset_session_state writes a fresh checkpoint_state.json with
    zero counters. Pins the per-session state shape."""
    checkpoint = tmp_path / "checkpoint_state.json"
    with (
        patch.dict("os.environ", {"DIVINEOS_HOME": str(tmp_path)}),
        patch("divineos.core.session_start._CHECKPOINT_STATE", checkpoint),
    ):
        reset_session_state()
        assert checkpoint.exists()
        state = json.loads(checkpoint.read_text(encoding="utf-8"))
        assert state["edits"] == 0
        assert state["tool_calls"] == 0
        assert state["checkpoints_run"] == 0


def test_reset_session_state_clears_auto_session_end_marker(tmp_path: Path) -> None:
    """The auto_session_end_emitted marker gets cleared so the next
    session can run its extract once without the prior marker blocking."""
    marker = tmp_path / "auto_session_end_emitted"
    marker.write_text("stale", encoding="utf-8")
    with (
        patch.dict("os.environ", {"DIVINEOS_HOME": str(tmp_path)}),
        patch("divineos.core.session_start._AUTO_SESSION_END_MARKER", marker),
    ):
        reset_session_state()
        assert not marker.exists()


def test_render_returns_full_when_under_threshold(tmp_path: Path) -> None:
    """When briefing+hud fits under the size threshold, the full
    wrapped context is returned with outcome 'injected_full'."""

    def _fake_render():
        return ("BRIEFING_CONTENT", "HUD_CONTENT")

    with patch("divineos.core.session_start.render_briefing_and_hud", _fake_render):
        context, diag = render_session_start_context(size_threshold=10000)
        assert "DIVINEOS SESSION START" in context
        assert "BRIEFING_CONTENT" in context
        assert "HUD_CONTENT" in context
        assert diag["outcome"] == "injected_full"


def test_render_returns_nudge_when_over_threshold(tmp_path: Path) -> None:
    """When briefing+hud exceeds the size threshold, the nudge form
    is returned with outcome 'injected_nudge'. The nudge tells the
    agent to run divineos briefing manually."""

    def _fake_render():
        return ("X" * 20000, "Y" * 5000)

    with patch("divineos.core.session_start.render_briefing_and_hud", _fake_render):
        context, diag = render_session_start_context(size_threshold=15000)
        assert "too large to auto-inject" in context
        assert "divineos briefing" in context
        assert diag["outcome"] == "injected_nudge"


def test_render_returns_empty_when_briefing_fails(tmp_path: Path) -> None:
    """Empty briefing → outcome 'empty_briefing' and empty context.
    The hook should not inject anything in this case."""

    def _fake_render():
        return ("", "")

    with patch("divineos.core.session_start.render_briefing_and_hud", _fake_render):
        context, diag = render_session_start_context()
        assert context == ""
        assert diag["outcome"] == "empty_briefing"


def test_log_session_start_writes_jsonl(tmp_path: Path) -> None:
    """Diagnostics are appended as JSON lines for after-the-fact
    debugging of whether the hook actually fired and in what shape."""
    log_file = tmp_path / "session_start_log.jsonl"
    with patch("divineos.core.session_start._SESSION_START_LOG", log_file):
        log_session_start(
            {
                "outcome": "injected_full",
                "payload_bytes": 1000,
                "briefing_bytes": 800,
                "hud_bytes": 200,
            }
        )
        assert log_file.exists()
        lines = log_file.read_text(encoding="utf-8").strip().split("\n")
        assert len(lines) == 1
        entry = json.loads(lines[0])
        assert entry["outcome"] == "injected_full"
        assert entry["payload_bytes"] == 1000


# --- the full briefing, the HUD only if it fits (Dad 2026-11-11; walk-c055846907b5) ---

from divineos.core.session_start import _assemble, _keep_hud_sections  # noqa: E402

HUD = (
    "============================================================\n"
    "# Handoff from Last Session\n\n"
    "Last session: 1 exchange. Intent: finish the attic.\n\n"
    "# Self-Model\n\nlots of self-model text\n\n"
    "# My Loadout\n\n" + ("loadout line\n" * 50) + "\n"
    "# OS Engagement\n\n- **Thinking queries:** 1 (briefing)\n"
    "============================================================"
)


def test_keep_hud_sections_keeps_only_the_handoff_and_engagement() -> None:
    kept = _keep_hud_sections(HUD)
    assert "Handoff from Last Session" in kept
    assert "Intent: finish the attic" in kept
    assert "OS Engagement" in kept
    assert "Thinking queries" in kept
    assert "loadout line" not in kept
    assert "lots of self-model text" not in kept


def test_keep_hud_sections_of_nothing_is_nothing() -> None:
    assert _keep_hud_sections("") == ""
    assert _keep_hud_sections("no headings here at all") == ""


def test_assemble_full_with_hud_when_everything_fits() -> None:
    context, diag = _assemble("BRIEFING", "HUDPART", threshold=5000)
    assert diag["outcome"] == "injected_full"
    assert diag["hud_included"] is True
    assert "BRIEFING" in context and "HUDPART" in context


def test_assemble_drops_the_hud_not_the_briefing_when_the_hud_would_overflow() -> None:
    context, diag = _assemble("B" * 6000, "H" * 5000, threshold=8000)
    assert diag["outcome"] == "injected_full"
    assert diag["hud_included"] is False
    assert "B" * 6000 in context and "H" * 100 not in context
    assert "HUD omitted" in context  # the route is visible in the room, not only in a log
    assert "divineos hud --brief" in context


def test_assemble_nudges_when_the_briefing_alone_is_too_big() -> None:
    context, diag = _assemble("B" * 9000, "", threshold=8000)
    assert diag["outcome"] == "injected_nudge"
    assert "too large to auto-inject" in context


def test_assemble_measures_utf8_bytes_not_characters() -> None:
    # 3,000 em dashes are 3,000 characters and 9,000 bytes: over an 8,000-byte limit by bytes only.
    briefing = "—" * 3000
    context, diag = _assemble(briefing, "", threshold=8000)
    assert diag["outcome"] == "injected_nudge"
    assert diag["payload_bytes"] > 8000


def test_assemble_boundary_equal_passes_and_one_over_nudges() -> None:
    from divineos.core import session_start as ss

    # The exact size the code reports for this briefing (the route line carries the briefing's own byte
    # count, so overhead is not a constant and cannot be guessed): a limit equal to it passes, one under nudges.
    context, diag = _assemble("x" * 100, "", threshold=10**9)
    exact = diag["payload_bytes"]
    assert exact == len(context.encode("utf-8"))
    _, ok = _assemble("x" * 100, "", threshold=exact)
    _, over = _assemble("x" * 100, "", threshold=exact - 1)
    assert ok["outcome"] == "injected_full"
    assert over["outcome"] == "injected_nudge"
    assert (
        ss._SIZE_THRESHOLD == 15000
    )  # a guarded number: observed platform limit, never moved on a guess


def test_assemble_records_a_short_hash_of_the_briefing_id_never_the_id() -> None:
    bid = "a1" * 16
    _, diag = _assemble(f"text\n=== BRIEFING-ID: {bid} ===\nmore", "", threshold=5000)
    assert diag["briefing_id_hash8"] and len(diag["briefing_id_hash8"]) == 8
    assert bid not in json.dumps(diag)


def test_a_nudge_clears_the_loaded_marker_and_a_full_injection_leaves_it(tmp_path: Path) -> None:
    marker = tmp_path / ".briefing_loaded"
    marker.write_text("{}", encoding="utf-8")

    def _big():
        return ("X" * 20000, "")

    with (
        patch("divineos.core.session_start.render_briefing_and_hud", _big),
        patch("divineos.core.session_start._briefing_marker_path", lambda: marker),
    ):
        _, diag = render_session_start_context(size_threshold=15000)
    assert diag["outcome"] == "injected_nudge"
    assert not marker.exists()

    marker.write_text("{}", encoding="utf-8")

    def _small():
        return ("small briefing", "")

    with (
        patch("divineos.core.session_start.render_briefing_and_hud", _small),
        patch("divineos.core.session_start._briefing_marker_path", lambda: marker),
    ):
        _, diag = render_session_start_context(size_threshold=15000)
    assert diag["outcome"] == "injected_full"
    assert marker.exists()


def test_log_session_start_records_hud_included_and_the_id_hash(tmp_path: Path) -> None:
    log_file = tmp_path / "session_start_log.jsonl"
    with patch("divineos.core.session_start._SESSION_START_LOG", log_file):
        log_session_start(
            {
                "outcome": "injected_full",
                "payload_bytes": 9000,
                "briefing_bytes": 7500,
                "hud_bytes": 0,
                "hud_included": False,
                "briefing_id_hash8": "deadbeef",
            }
        )
    entry = json.loads(log_file.read_text(encoding="utf-8").strip())
    assert entry["hud_included"] is False
    assert entry["briefing_id_hash8"] == "deadbeef"
