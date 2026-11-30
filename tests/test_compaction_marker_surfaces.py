"""The refusal and the clear for the compaction marker, as router surfaces (PreToolUse and PostToolUse).

Written BEFORE the module it tests, so it fails first on one thing: ``divineos.core.compaction_marker_surfaces``
does not exist yet. The pure rules live in ``divineos.core.compaction_marker`` (Aria's, carried, 58 tests); these
tests pin only what the two surfaces add: the payload shapes the harness really hands them (measured 2026-11-29,
see the draft ``the_briefing_must_print_to_the_reader_after_every_compaction_before_anything_changes_draft``),
and the registration.

Measured payload facts these tests rest on: PostToolUse hands ``tool_response`` (NOT ``tool_result``); for Bash
it holds ``stdout``; for Read the text is in ``tool_response["file"]["content"]``; the command the hook sees carries
the harness prefix ``set -o pipefail;``.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import compaction_marker as cm
from divineos.core import hook_router as hr
from divineos.core import hook_surfaces as hs
from divineos.core.compaction_marker_surfaces import clear_surface, gate_surface

BANNER = "=== BRIEFING-ID: " + "a" * 32 + " ==="
SESSION = "session-one"


@pytest.fixture()
def hud(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.setattr("divineos.core._hud_io._get_hud_dir", lambda: tmp_path)
    return tmp_path


def _raise(hud, session=SESSION, boundary="2026-11-29T22:26:40.488Z"):
    assert cm.write_marker(hud, boundary, session) is True


def _pre(tool, **tool_input):
    return {"tool_name": tool, "tool_input": tool_input, "session_id": SESSION}


def _post_bash(command, stdout, session=SESSION):
    return {
        "tool_name": "Bash",
        "tool_input": {"command": command},
        "tool_response": {"stdout": stdout, "stderr": "", "interrupted": False},
        "session_id": session,
    }


# ---- the refusal -------------------------------------------------------------------------------------------


def test_no_marker_means_no_opinion(hud):
    assert gate_surface(_pre("Edit", file_path="x.py")) is None


@pytest.mark.parametrize(
    "tool",
    [
        "Edit",
        "Write",
        "PowerShell",
        "Agent",
        "NotebookEdit",
        "mcp__something__write",
        "A_Tool_Added_Next_Year",
    ],
)
def test_a_standing_marker_refuses_every_tool_that_is_not_named(hud, tool):
    _raise(hud)
    out = gate_surface(_pre(tool))
    assert out is not None and out.refused is True


def test_the_refusal_is_a_json_deny_and_teaches_the_one_command(hud):
    _raise(hud)
    out = gate_surface(_pre("Edit", file_path="x.py"))
    assert out.json_deny is True
    assert cm.ACCEPTED_COMMAND in out.reason


@pytest.mark.parametrize("tool", ["Read", "Grep", "Glob", "ToolSearch"])
def test_looking_stays_open_while_the_marker_stands(hud, tool):
    _raise(hud)
    assert gate_surface(_pre(tool)) is None


def test_the_exact_command_passes_and_so_does_the_harness_prefix(hud):
    _raise(hud)
    assert gate_surface(_pre("Bash", command="divineos briefing")) is None
    assert gate_surface(_pre("Bash", command="set -o pipefail; divineos briefing")) is None


@pytest.mark.parametrize(
    "command",
    [
        "divineos briefing; ls",
        "divineos briefing && ls",
        "divineos briefing | head",
        "divineos briefing > /dev/null 2>&1",
        "divineos briefing --mini",
        'cd "C:/DIVINE OS/DivineOS-Experimental" && divineos briefing',
        "git commit -m x",
    ],
)
def test_anything_but_the_exact_command_is_refused(hud, command):
    _raise(hud)
    out = gate_surface(_pre("Bash", command=command))
    assert out is not None and out.refused is True


def test_a_marker_for_another_session_does_not_stop_this_one(hud):
    _raise(hud, session="someone-else")
    assert gate_surface(_pre("Edit", file_path="x.py")) is None


def test_a_marker_that_cannot_be_read_still_refuses_and_says_so(hud):
    (hud / cm.MARKER_NAME).write_text("{not json", encoding="utf-8")
    out = gate_surface(_pre("Edit", file_path="x.py"))
    assert out is not None and out.refused is True
    assert "could not be read" in out.reason


# ---- the clear ---------------------------------------------------------------------------------------------


def test_the_exact_command_with_the_banner_in_stdout_clears_the_marker(hud):
    _raise(hud)
    clear_surface(_post_bash("divineos briefing", "intro\n" + BANNER + "\nrest"))
    assert not (hud / cm.MARKER_NAME).exists()
    assert gate_surface(_pre("Edit", file_path="x.py")) is None


def test_the_harness_prefix_on_the_command_the_hook_sees_still_clears(hud):
    _raise(hud)
    clear_surface(_post_bash("set -o pipefail; divineos briefing", BANNER))
    assert not (hud / cm.MARKER_NAME).exists()


def test_the_right_command_without_the_banner_clears_nothing(hud):
    _raise(hud)
    clear_surface(_post_bash("divineos briefing", "the loader printed a nudge instead"))
    assert (hud / cm.MARKER_NAME).exists()


def test_a_banner_after_a_different_command_clears_nothing(hud):
    _raise(hud)
    clear_surface(_post_bash("echo hello", BANNER))
    assert (hud / cm.MARKER_NAME).exists()


def test_a_banner_in_a_read_that_is_not_the_calls_output_file_clears_nothing(hud):
    _raise(hud)
    payload = {
        "tool_name": "Read",
        "tool_input": {"file_path": "some_old_note.md"},
        "tool_response": {"file": {"content": BANNER}},
        "session_id": SESSION,
    }
    clear_surface(payload)
    assert (hud / cm.MARKER_NAME).exists()


def test_the_wrong_payload_key_is_not_read_as_a_result(hud):
    """The codebase has two names for the result (`tool_response` and `tool_result`); only the measured one counts."""
    _raise(hud)
    payload = {
        "tool_name": "Bash",
        "tool_input": {"command": "divineos briefing"},
        "tool_result": {"output": BANNER},
        "session_id": SESSION,
    }
    clear_surface(payload)
    assert (hud / cm.MARKER_NAME).exists()


def test_a_payload_that_cannot_be_read_is_reported_and_clears_nothing(hud):
    _raise(hud)
    out = clear_surface({"tool_name": "Bash"})
    assert (hud / cm.MARKER_NAME).exists()
    assert out is None or out.refused is False


def test_clearing_records_the_boundary_so_a_late_second_writer_cannot_raise_it_again(hud):
    _raise(hud, boundary="2026-11-29T22:26:40.488Z")
    clear_surface(_post_bash("divineos briefing", BANNER))
    assert cm.write_marker(hud, "2026-11-29T22:26:40.488Z", SESSION) is False


SLOW_NOTICE = (
    "Command did not complete within its 120s timeout and was moved to the background (ID: bx1). "
    "Output is being written to: {path}. You will be notified when it completes."
)


def _read_of(path, content):
    return {
        "tool_name": "Read",
        "tool_input": {"file_path": path},
        "tool_response": {"file": {"content": content}},
        "session_id": SESSION,
    }


def test_a_slow_briefing_call_clears_nothing_but_remembers_where_its_output_will_be(hud):
    """The route that has never run: the call returns a background notice with no banner, so the marker stands."""
    _raise(hud)
    out_path = "C:/tmp/tasks/bx1.output"
    clear_surface(_post_bash("divineos briefing", SLOW_NOTICE.format(path=out_path)))
    assert (hud / cm.MARKER_NAME).exists()


def test_reading_that_calls_own_output_file_with_the_banner_in_it_clears_the_marker(hud):
    _raise(hud)
    out_path = "C:/tmp/tasks/bx1.output"
    clear_surface(_post_bash("divineos briefing", SLOW_NOTICE.format(path=out_path)))
    clear_surface(_read_of(out_path, "text\n" + BANNER + "\nmore"))
    assert not (hud / cm.MARKER_NAME).exists()


def test_reading_some_other_file_with_a_banner_in_it_still_clears_nothing_after_a_slow_call(hud):
    _raise(hud)
    clear_surface(
        _post_bash("divineos briefing", SLOW_NOTICE.format(path="C:/tmp/tasks/bx1.output"))
    )
    clear_surface(_read_of("C:/tmp/tasks/another.output", BANNER))
    assert (hud / cm.MARKER_NAME).exists()


def test_a_windows_notice_with_backslashes_still_matches_a_read_written_with_forward_slashes(hud):
    """The real notice on this machine names its file with backslashes; a Read may be written either way."""
    _raise(hud)
    back = "C:\\Users\\x\\tasks\\bx1.output"
    clear_surface(_post_bash("divineos briefing", SLOW_NOTICE.format(path=back)))
    clear_surface(_read_of("C:/Users/x/tasks/bx1.output", BANNER))
    assert not (hud / cm.MARKER_NAME).exists()


def test_and_the_other_way_round(hud):
    _raise(hud)
    clear_surface(
        _post_bash("divineos briefing", SLOW_NOTICE.format(path="C:/Users/x/tasks/bx1.output"))
    )
    clear_surface(_read_of("C:\\Users\\x\\tasks\\bx1.output", BANNER))
    assert not (hud / cm.MARKER_NAME).exists()


def test_a_slow_call_for_any_other_command_does_not_name_a_file_that_can_clear(hud):
    _raise(hud)
    clear_surface(_post_bash("sleep 200", SLOW_NOTICE.format(path="C:/tmp/tasks/other.output")))
    clear_surface(_read_of("C:/tmp/tasks/other.output", BANNER))
    assert (hud / cm.MARKER_NAME).exists()


# ---- the second witness: the gate looks at the transcript when no marker stands ---------------------------


def _transcript(tmp_path, *stamps):
    """A transcript with one compaction record per stamp, and ordinary lines between them."""
    lines = []
    for stamp in stamps:
        lines.append(json.dumps({"type": "user", "message": {"content": "hello"}}))
        lines.append(
            json.dumps({"type": "system", "subtype": "compact_boundary", "timestamp": stamp})
        )
    path = tmp_path / "transcript.jsonl"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(path)


def _pre_with_transcript(tool, transcript_path, **tool_input):
    return {
        "tool_name": tool,
        "tool_input": tool_input,
        "session_id": SESSION,
        "transcript_path": transcript_path,
    }


def test_a_never_cleared_compaction_in_the_transcript_raises_the_marker_and_refuses_at_once(
    hud, tmp_path
):
    """No hook raised the marker (a missed start, a seat without the writer): the gate itself notices."""
    path = _transcript(tmp_path, "2026-11-29T22:26:40.488Z")
    out = gate_surface(_pre_with_transcript("Edit", path, file_path="x.py"))
    assert out is not None and out.refused is True
    assert (hud / cm.MARKER_NAME).exists()


def test_a_compaction_already_cleared_does_not_come_back_through_the_witness(hud, tmp_path):
    path = _transcript(tmp_path, "2026-11-29T22:26:40.488Z")
    _raise(hud, boundary="2026-11-29T22:26:40.488Z")
    clear_surface(_post_bash("divineos briefing", BANNER))
    assert gate_surface(_pre_with_transcript("Edit", path, file_path="x.py")) is None
    assert not (hud / cm.MARKER_NAME).exists()


def test_a_newer_compaction_than_the_last_clear_raises_it_again(hud, tmp_path):
    _raise(hud, boundary="2026-11-29T12:09:43.169Z")
    clear_surface(_post_bash("divineos briefing", BANNER))
    path = _transcript(tmp_path, "2026-11-29T12:09:43.169Z", "2026-11-29T22:26:40.488Z")
    out = gate_surface(_pre_with_transcript("Edit", path, file_path="x.py"))
    assert out is not None and out.refused is True


def test_a_transcript_with_no_compaction_raises_nothing_and_invents_nothing(hud, tmp_path):
    path = _transcript(tmp_path)
    assert gate_surface(_pre_with_transcript("Edit", path, file_path="x.py")) is None
    assert not (hud / cm.MARKER_NAME).exists()


def test_no_transcript_path_in_the_payload_is_not_a_reason_to_refuse(hud):
    assert gate_surface(_pre("Edit", file_path="x.py")) is None


def test_a_transcript_that_cannot_be_read_does_not_wall_me_in(hud, tmp_path):
    missing = str(tmp_path / "missing.jsonl")
    assert gate_surface(_pre_with_transcript("Edit", missing, file_path="x.py")) is None


def test_the_witness_does_not_stop_the_command_that_clears_it(hud, tmp_path):
    path = _transcript(tmp_path, "2026-11-29T22:26:40.488Z")
    assert gate_surface(_pre_with_transcript("Bash", path, command="divineos briefing")) is None
    assert (hud / cm.MARKER_NAME).exists()


# ---- the registration --------------------------------------------------------------------------------------


def test_install_registers_the_refusal_after_the_briefing_gate_and_the_clear_after_a_tool(hud):
    hs.install()
    pre = hr.registered("PreToolUse")
    post = hr.registered("PostToolUse")
    assert "compaction_marker" in pre
    assert pre.index("require_briefing") < pre.index("compaction_marker")
    assert "compaction_marker_clear" in post


def test_the_registered_surfaces_are_the_ones_tested_here(hud):
    hs.install()
    from divineos.core import compaction_marker_surfaces as mod

    pre = dict(hr._REGISTRY["PreToolUse"])
    post = dict(hr._REGISTRY["PostToolUse"])
    assert pre["compaction_marker"] is mod.gate_surface
    assert post["compaction_marker_clear"] is mod.clear_surface
