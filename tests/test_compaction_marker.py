"""The compaction marker: after a compaction, nothing that changes anything passes until the briefing has
printed to the reader by one exact command (docs/drafts/the_briefing_must_print_to_the_reader_after_every_
compaction_before_anything_changes_draft_2026-11-29.md, walk-aa27125b8fda).

Written FIRST, before any gate code. Every case below comes from the walk: Knuth's boundaries, Lamport's
partial order (boundary id, never an mtime), Aether's six breaks (default-deny, the exact command, the slow
call, the session key, the doorman's own load, tool plus command plus banner), and Breaker's single constant.

These tests exercise the functions against a real throwaway hud directory. The acceptance test that fires the
REAL PreToolUse registration in settings.json is separate (it needs the probe's answer about the PostToolUse
payload first); this file pins the logic that registration will call.
"""

import json

import pytest

from divineos.core.compaction_marker import (
    ACCEPTED_COMMAND,
    clear_if_loaded,
    gate_decision,
    refusal_message,
    write_marker,
)

BANNER = "=== BRIEFING-ID: 065aefe07582a3a6910ca6140e91e987 ===\nHold this in context."
KEY = "82a37ecc-b4e1-4190-8c35-1c15b89f251b"
B1 = "2026-11-29T17:53:45.776Z"
B2 = "2026-11-30T03:10:00.000Z"


@pytest.fixture
def hud(tmp_path):
    return tmp_path / "hud"


def allowed(hud, tool, command=None, key=KEY):
    tool_input = {"command": command} if command is not None else {}
    ok, _ = gate_decision(hud, key, tool, tool_input)
    return ok


# ---- no marker, no refusal (Knuth: zero) -------------------------------------------------------------


def test_no_marker_means_nothing_is_refused(hud):
    assert allowed(hud, "Edit")
    assert allowed(hud, "Bash", "git commit -m x")


# ---- default-deny: an allow-list, never a deny-list (Aether break 1) ---------------------------------


@pytest.mark.parametrize("tool", ["Read", "Grep", "Glob", "ToolSearch"])
def test_reading_stays_open_while_the_marker_stands(hud, tool):
    write_marker(hud, B1, KEY)
    assert allowed(hud, tool)


@pytest.mark.parametrize(
    "tool",
    [
        "Edit",
        "Write",
        "NotebookEdit",
        "PowerShell",
        "Agent",
        "Artifact",
        "SendUserFile",
        "mcp__anything__write",
        "SomeToolAddedNextYear",
    ],
)
def test_every_tool_not_named_is_refused(hud, tool):
    write_marker(hud, B1, KEY)
    assert not allowed(hud, tool)


# ---- the one command is EXACT (Aether break 2) -------------------------------------------------------


def test_the_exact_briefing_command_is_allowed(hud):
    write_marker(hud, B1, KEY)
    assert allowed(hud, "Bash", ACCEPTED_COMMAND)
    assert allowed(hud, "Bash", "  " + ACCEPTED_COMMAND + "  ")


def test_the_harness_pipefail_prefix_is_stripped_not_trusted_typed(hud):
    write_marker(hud, B1, KEY)
    assert allowed(hud, "Bash", "set -o pipefail; " + ACCEPTED_COMMAND)


@pytest.mark.parametrize(
    "command",
    [
        ACCEPTED_COMMAND + "; rm x",
        ACCEPTED_COMMAND + " && git commit -m x",
        ACCEPTED_COMMAND + " || true",
        ACCEPTED_COMMAND + " | head",
        ACCEPTED_COMMAND + " &",
        ACCEPTED_COMMAND + " > /tmp/x",
        ACCEPTED_COMMAND + " --mini",
        ACCEPTED_COMMAND + " --legacy",
        ACCEPTED_COMMAND + "\nrm x",
        "echo `" + ACCEPTED_COMMAND + "`",
        "$(" + ACCEPTED_COMMAND + ")",
        'cd "C:/DIVINE OS/repo" && ' + ACCEPTED_COMMAND,
        ACCEPTED_COMMAND + " >/dev/null 2>&1",
        "git commit -m x",
    ],
)
def test_anything_but_the_exact_command_is_refused(hud, command):
    write_marker(hud, B1, KEY)
    assert not allowed(hud, "Bash", command)


def test_the_refusal_names_the_exact_accepted_form(hud):
    write_marker(hud, B1, KEY)
    ok, reason = gate_decision(hud, KEY, "Edit", {})
    assert not ok
    assert ACCEPTED_COMMAND in reason and ACCEPTED_COMMAND in refusal_message()


# ---- Knuth: the marker file itself at its boundaries ------------------------------------------------


def test_a_corrupt_marker_fails_closed_and_names_itself(hud):
    hud.mkdir(parents=True)
    (hud / "compacted_not_reloaded.json").write_text("{not json", encoding="utf-8")
    ok, reason = gate_decision(hud, KEY, "Edit", {})
    assert not ok and "marker" in reason.lower()
    assert allowed(hud, "Read")


def test_an_empty_marker_fails_closed(hud):
    hud.mkdir(parents=True)
    (hud / "compacted_not_reloaded.json").write_text("", encoding="utf-8")
    assert not allowed(hud, "Edit")


def test_a_marker_for_another_session_does_not_refuse_this_one(hud):
    write_marker(hud, B1, "some-other-session")
    assert allowed(hud, "Edit")


def test_the_key_unknown_matches_any_session_and_refuses(hud):
    write_marker(hud, B1, "unknown")
    assert not allowed(hud, "Edit", key=KEY)
    write_marker(hud, B1, KEY)
    assert not allowed(hud, "Edit", key="unknown")


# ---- clearing: tool AND exact command AND banner, all three (Aether breaks 3 and 6) ------------------


def test_clears_only_on_bash_exact_command_with_the_banner(hud):
    write_marker(hud, B1, KEY)
    assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert allowed(hud, "Edit")


def test_a_banner_inside_a_read_clears_nothing(hud):
    write_marker(hud, B1, KEY)
    assert not clear_if_loaded(hud, "Read", {"file_path": "old_note.md"}, BANNER)
    assert not allowed(hud, "Edit")


def test_the_right_command_with_no_banner_clears_nothing(hud):
    write_marker(hud, B1, KEY)
    assert not clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, "briefing took too long")
    assert not allowed(hud, "Edit")


def test_a_backgrounded_slow_run_returns_no_banner_and_the_marker_stands(hud):
    write_marker(hud, B1, KEY)
    moved = "Command running in background with ID: b123. Output is being written to: C:/tmp/b123.output."
    assert not clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, moved)
    assert not allowed(hud, "Edit")


def test_reading_that_calls_own_output_file_with_the_banner_clears(hud, tmp_path):
    """Aether break 3: the output of a slow run arrives later as a notification; a Read of that very output file,
    banner in the text opened, counts."""
    write_marker(hud, B1, KEY)
    out = tmp_path / "b123.output"
    out.write_text(BANNER, encoding="utf-8")
    assert clear_if_loaded(hud, "Read", {"file_path": str(out)}, BANNER, call_output_file=str(out))
    assert allowed(hud, "Edit")


def test_a_wrong_command_with_a_banner_in_its_output_clears_nothing(hud):
    write_marker(hud, B1, KEY)
    assert not clear_if_loaded(hud, "Bash", {"command": "cat old_briefing.txt"}, BANNER)
    assert not allowed(hud, "Edit")


# ---- Lamport: boundary ids, not mtimes ---------------------------------------------------------------


def test_a_late_second_writer_for_a_cleared_boundary_is_ignored(hud):
    write_marker(hud, B1, KEY)
    assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    write_marker(hud, B1, KEY)  # the token trigger lands AFTER the clear, for the same compaction
    assert allowed(hud, "Edit")


def test_a_newer_compaction_after_a_clear_raises_the_marker_again(hud):
    write_marker(hud, B1, KEY)
    clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    write_marker(hud, B2, KEY)
    assert not allowed(hud, "Edit")


def test_a_second_compaction_before_a_reload_overwrites_with_the_newer_boundary(hud):
    write_marker(hud, B1, KEY)
    write_marker(hud, B2, KEY)
    data = json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))
    assert data["boundary"] == B2


def test_the_invariant_no_changing_tool_passes_while_the_latest_boundary_is_uncleared(hud):
    for b in (B1, B2):
        write_marker(hud, b, KEY)
        for tool in ("Edit", "Write", "PowerShell", "Agent"):
            assert not allowed(hud, tool)
        assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
        assert allowed(hud, "Edit")


# ---- Breaker: one constant, imported by every door ---------------------------------------------------


def test_the_he_spoke_door_lets_the_accepted_command_through():
    from divineos.core.his_voice_ends_the_turn import let_through

    assert let_through("Bash", {"command": ACCEPTED_COMMAND})
