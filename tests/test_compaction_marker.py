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
    boundary_from_transcript,
    clear_if_loaded,
    gate_decision,
    main,
    peek_marker,
    raise_from_hook_payload,
    raise_from_transcript,
    refusal_message,
    run_from_payload_text,
    unlock_sentence,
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


# ---- the writer: the compaction's OWN id, read from the transcript, so every writer agrees -----------
# (Lamport: two writers that each stamp their own clock would disagree about which compaction this is, and
# the later one could re-raise a marker the reader had already cleared.)


def _line(obj):
    return json.dumps(obj) + "\n"


def _boundary(ts):
    return _line({"type": "system", "subtype": "compact_boundary", "timestamp": ts})


def test_the_boundary_is_the_transcripts_own_compaction_record(tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(
        _line({"type": "user", "timestamp": "2026-11-29T10:00:00.000Z"})
        + _boundary(B1)
        + _line({"type": "assistant", "timestamp": "2026-11-29T18:00:00.000Z"}),
        encoding="utf-8",
    )
    assert boundary_from_transcript(str(t)) == B1


def test_the_latest_of_several_boundaries_wins(tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(
        _boundary(B1) + _line({"type": "user"}) + _boundary(B2) + _line({"type": "user"}),
        encoding="utf-8",
    )
    assert boundary_from_transcript(str(t)) == B2


def test_a_transcript_with_no_compaction_has_no_boundary(tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_line({"type": "user"}) + _line({"type": "assistant"}), encoding="utf-8")
    assert boundary_from_transcript(str(t)) is None


def test_a_missing_transcript_is_none_not_a_crash(tmp_path):
    assert boundary_from_transcript(str(tmp_path / "nope.jsonl")) is None
    assert boundary_from_transcript("") is None
    assert boundary_from_transcript(None) is None


def test_only_the_tail_is_read_and_a_cut_first_line_is_skipped(tmp_path):
    t = tmp_path / "s.jsonl"
    filler = "".join(_line({"type": "user", "text": "x" * 80}) for _ in range(200))
    t.write_text(filler + _boundary(B2) + _line({"type": "user"}), encoding="utf-8")
    assert boundary_from_transcript(str(t), tail_bytes=600) == B2


def test_a_compact_start_raises_the_marker_with_the_transcripts_boundary(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    payload = {"source": "compact", "session_id": KEY, "transcript_path": str(t)}
    assert raise_from_hook_payload(hud, payload, "2026-11-30T00:00:00.000Z") == "raised"
    data = json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))
    assert data == {"boundary": B1, "session_key": KEY}


def test_a_start_that_is_not_a_compaction_raises_nothing(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    for source in ("startup", "resume", "clear", ""):
        payload = {"source": source, "session_id": KEY, "transcript_path": str(t)}
        assert raise_from_hook_payload(hud, payload, B2) == "ignored_source"
    assert allowed(hud, "Edit")


def test_with_no_boundary_in_the_transcript_the_hooks_own_clock_is_used(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_line({"type": "user"}), encoding="utf-8")
    payload = {"source": "compact", "session_id": KEY, "transcript_path": str(t)}
    assert raise_from_hook_payload(hud, payload, B2) == "raised"
    assert (
        json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))["boundary"]
        == B2
    )


def test_a_second_writer_for_a_boundary_already_cleared_is_reported_and_ignored(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    payload = {"source": "compact", "session_id": KEY, "transcript_path": str(t)}
    assert raise_from_hook_payload(hud, payload, B2) == "raised"
    assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert raise_from_hook_payload(hud, payload, B2) == "already_cleared"
    assert allowed(hud, "Edit")


def test_the_session_key_falls_back_the_way_the_reset_hook_does(hud, tmp_path):
    import hashlib

    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    raise_from_hook_payload(hud, {"source": "compact", "transcript_path": str(t)}, B2)
    want = hashlib.sha1(str(t).encode()).hexdigest()[:12]
    got = json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))[
        "session_key"
    ]
    assert got == want
    raise_from_hook_payload(hud, {"source": "compact"}, "2026-12-01T00:00:00.000Z")
    got = json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))[
        "session_key"
    ]
    assert got == "unknown"


# ---- Aether's break (2026-11-29): boundaries are INSTANTS, not strings -------------------------------
# '2026-11-29T17:53:45Z' sorts AFTER '2026-11-29T17:53:45.123Z' as text (Z after the dot), so the same moment written
# without milliseconds re-raised a marker the reader had already cleared. Reproduced with a control before the fix.


def test_the_same_instant_without_milliseconds_does_not_reraise_a_cleared_marker(hud):
    write_marker(hud, "2026-11-29T17:53:45.123Z", KEY)
    assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert (
        write_marker(hud, "2026-11-29T17:53:45Z", KEY) is False
    )  # the same moment, another spelling
    assert write_marker(hud, "2026-11-29T17:53:45.123+00:00", KEY) is False
    assert allowed(hud, "Edit")


def test_an_older_instant_in_the_same_format_is_still_ignored(hud):
    write_marker(hud, "2026-11-29T17:53:45.123Z", KEY)
    clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert write_marker(hud, "2026-11-29T17:53:44.000Z", KEY) is False


def test_a_later_instant_without_milliseconds_is_newer_and_raises(hud):
    write_marker(hud, "2026-11-29T17:53:45.123Z", KEY)
    clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert write_marker(hud, "2026-11-29T17:53:46Z", KEY) is True
    assert not allowed(hud, "Edit")


def test_the_stored_boundary_is_one_canonical_spelling(hud):
    write_marker(hud, "2026-11-29T17:53:45Z", KEY)
    data = json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))
    assert data["boundary"] == "2026-11-29T17:53:45.000Z"


def test_a_boundary_that_is_not_a_timestamp_is_refused_loudly_by_the_writer(hud):
    with pytest.raises(ValueError):
        write_marker(hud, "last tuesday", KEY)


def test_a_garbage_boundary_in_the_transcript_falls_back_to_the_hooks_clock(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary("not a time"), encoding="utf-8")
    payload = {"source": "compact", "session_id": KEY, "transcript_path": str(t)}
    assert raise_from_hook_payload(hud, payload, B2) == "raised"
    assert (
        json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))["boundary"]
        == B2
    )


def test_the_entry_point_raises_from_the_payload_text_a_hook_pipes_in(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    text = json.dumps({"source": "compact", "session_id": KEY, "transcript_path": str(t)})
    assert run_from_payload_text(text, hud, B2) == "raised"
    assert not allowed(hud, "Edit")


def test_unreadable_payload_text_is_reported_and_raises_nothing(hud):
    assert run_from_payload_text("{not json", hud, B2) == "unreadable_payload"
    assert run_from_payload_text("", hud, B2) == "unreadable_payload"
    assert allowed(hud, "Edit")


# --- the lazy second witness: the gate re-reads the transcript when the start hook never raised the marker ---


def _payload(t):
    return {"session_id": KEY, "transcript_path": str(t)}


def test_the_gate_witness_raises_when_the_transcript_holds_an_uncleared_compaction(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    assert raise_from_transcript(hud, _payload(t)) == "raised"
    assert not allowed(hud, "Edit")


def test_the_gate_witness_ignores_a_compaction_already_cleared(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    write_marker(hud, B1, KEY)
    assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert raise_from_transcript(hud, _payload(t)) == "already_cleared"
    assert allowed(hud, "Edit")


def test_the_gate_witness_never_invents_a_boundary_from_its_own_clock(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_line({"type": "user"}), encoding="utf-8")
    assert raise_from_transcript(hud, _payload(t)) == "no_boundary"
    assert raise_from_transcript(hud, {"session_id": KEY}) == "no_boundary"
    assert allowed(hud, "Edit")


def test_the_gate_witness_raises_for_a_newer_compaction_after_an_older_clear(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    write_marker(hud, B1, KEY)
    clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    t.write_text(_boundary(B1) + _boundary(B2), encoding="utf-8")
    assert raise_from_transcript(hud, _payload(t)) == "raised"
    assert not allowed(hud, "Edit")


def test_a_garbled_latest_record_does_not_hide_an_earlier_real_compaction(hud, tmp_path):
    # BFBA second break: the latest record by position was garbage, so the witness saw no compaction at all and
    # left the door open although a real, uncleared one stood earlier in the same file.
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1) + _boundary("not a time"), encoding="utf-8")
    assert boundary_from_transcript(str(t)) == B1
    assert raise_from_transcript(hud, _payload(t)) == "raised"
    assert not allowed(hud, "Edit")


def test_records_out_of_order_take_the_latest_instant_not_the_last_line(tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B2) + _boundary(B1), encoding="utf-8")
    assert boundary_from_transcript(str(t)) == B2


def test_the_refusal_names_the_way_out_if_the_briefing_command_itself_fails():
    # A wall that does not say how to get out is a trap: with a marker standing, Edit, Write and every Bash
    # command but the exact briefing are refused, so if that command fails nobody inside can delete the file.
    message = refusal_message()
    assert "compacted_not_reloaded.json" in message
    assert "Dad" in message
    assert "outside" in message


def test_the_refusal_prints_the_exact_marker_path_from_the_real_hud_directory(hud):
    # Aether, 2026-11-30: print the path the gate actually reads, never a typed one, so it is right on both seats.
    write_marker(hud, B1, KEY)
    ok, reason = gate_decision(hud, KEY, "Edit", {})
    assert not ok
    assert str(hud / "compacted_not_reloaded.json") in reason


def test_an_unreadable_marker_refusal_also_prints_the_exact_path(hud):
    hud.mkdir(parents=True)
    (hud / "compacted_not_reloaded.json").write_text("{not json", encoding="utf-8")
    ok, reason = gate_decision(hud, KEY, "Bash", {"command": "ls"})
    assert not ok
    assert str(hud / "compacted_not_reloaded.json") in reason


def test_the_unlock_sentence_is_one_function_the_refusal_reuses(hud):
    # Aether's briefing guard needs the same sentence and path; one function so the messages cannot drift apart.
    path = hud / "compacted_not_reloaded.json"
    sentence = unlock_sentence(path)
    assert str(path) in sentence
    assert "Dad" in sentence
    assert "outside the hooks" in sentence
    assert sentence in refusal_message(path)


def test_the_unlock_sentence_never_looks_like_the_banner(hud):
    from divineos.core.compaction_marker import _BANNER

    assert not _BANNER.search(unlock_sentence(hud / "compacted_not_reloaded.json"))
    assert not _BANNER.search(unlock_sentence(None))


# --- the peek: the other seat (or a plain terminal) asks whether a marker stands, and it never writes ---


def _snapshot(folder):
    if not folder.exists():
        return None
    return {p.name: p.read_bytes() for p in sorted(folder.iterdir())}


def test_peek_says_none_for_a_folder_with_no_marker(hud):
    hud.mkdir(parents=True)
    assert peek_marker(hud) == {"state": "none"}


def test_peek_reports_a_standing_marker_the_real_writer_made(hud):
    write_marker(hud, B1, KEY)
    assert peek_marker(hud) == {"state": "standing", "boundary": B1, "session_key": KEY}


def test_peek_says_none_after_the_real_clear_step_cleared_it(hud):
    write_marker(hud, B1, KEY)
    assert clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    assert peek_marker(hud) == {"state": "none"}


def test_peek_says_unreadable_for_a_marker_it_cannot_parse(hud):
    hud.mkdir(parents=True)
    (hud / "compacted_not_reloaded.json").write_text("{not json", encoding="utf-8")
    assert peek_marker(hud) == {"state": "unreadable"}


def test_peek_says_unreadable_for_an_empty_marker_file_and_for_a_null_boundary(hud):
    hud.mkdir(parents=True)
    (hud / "compacted_not_reloaded.json").write_text("", encoding="utf-8")
    assert peek_marker(hud) == {"state": "unreadable"}
    (hud / "compacted_not_reloaded.json").write_text(
        '{"boundary": null, "session_key": "x"}', encoding="utf-8"
    )
    assert peek_marker(hud) == {"state": "unreadable"}


def test_peek_says_cannot_look_for_a_folder_that_is_not_there_and_never_none(hud):
    # Looking failed and nothing found are different states; the first must never read as the second.
    assert not hud.exists()
    assert peek_marker(hud) == {"state": "cannot_look"}


def test_peek_says_cannot_look_when_the_path_is_a_file_not_a_folder(tmp_path):
    not_a_folder = tmp_path / "hud"
    not_a_folder.write_text("x", encoding="utf-8")
    assert peek_marker(not_a_folder)["state"] == "cannot_look"


def test_a_boundary_equal_to_the_cleared_through_instant_is_none_not_standing(hud):
    write_marker(hud, B1, KEY)
    clear_if_loaded(hud, "Bash", {"command": ACCEPTED_COMMAND}, BANNER)
    (hud / "compacted_not_reloaded.json").write_text(
        json.dumps({"boundary": "2026-11-29T17:53:45Z", "session_key": KEY}), encoding="utf-8"
    )
    # the same instant as the cleared one, written without milliseconds
    assert peek_marker(hud) == {"state": "none"}


def test_peek_never_writes_in_any_of_its_answers(hud, tmp_path):
    # the invariant: the folder listing and every file's bytes are identical before and after
    cases = []
    cases.append(hud)  # absent folder
    h2 = tmp_path / "h2"
    h2.mkdir()
    cases.append(h2)  # empty folder
    h3 = tmp_path / "h3"
    write_marker(h3, B1, KEY)
    cases.append(h3)  # standing
    h4 = tmp_path / "h4"
    h4.mkdir()
    (h4 / "compacted_not_reloaded.json").write_text("{not json", encoding="utf-8")
    cases.append(h4)  # unreadable
    for folder in cases:
        before = _snapshot(folder)
        peek_marker(folder)
        assert _snapshot(folder) == before


def test_the_peek_command_line_prints_the_state_word_and_never_clears(hud, capsys):
    write_marker(hud, B1, KEY)
    assert main(["--peek", str(hud)]) == 0
    out = capsys.readouterr().out
    assert "standing" in out
    assert B1 in out
    assert (hud / "compacted_not_reloaded.json").exists()


def test_the_peek_command_line_names_the_folder_it_actually_looked_at(hud, capsys):
    # Found 2026-11-30: a bash-style /tmp path was silently turned into another folder, the peek answered "none"
    # for the wrong folder, and nothing in the answer said which folder it was. Prove the object you opened.
    hud.mkdir(parents=True)
    main(["--peek", str(hud)])
    assert json.loads(capsys.readouterr().out)["looked_at"] == str(hud.resolve())


def test_the_peek_command_line_says_cannot_look_for_a_missing_folder(hud, capsys):
    main(["--peek", str(hud)])
    assert "cannot_look" in capsys.readouterr().out


def test_a_stamp_that_is_not_text_does_not_crash_the_reader_or_hide_a_real_one(tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(
        _boundary(B1)
        + _line({"type": "system", "subtype": "compact_boundary", "timestamp": 12345})
        + _line({"type": "system", "subtype": "compact_boundary", "timestamp": None})
        + _line({"type": "system", "subtype": "compact_boundary"}),
        encoding="utf-8",
    )
    assert boundary_from_transcript(str(t)) == B1


def test_a_marker_for_another_session_still_binds_the_witness_to_this_transcript(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B2), encoding="utf-8")
    other = {"session_id": "another-session-key", "transcript_path": str(t)}
    assert raise_from_transcript(hud, other) == "raised"
    assert json.loads((hud / "compacted_not_reloaded.json").read_text(encoding="utf-8"))[
        "session_key"
    ] == ("another-session-key")


def test_the_same_instant_in_two_spellings_is_one_compaction(tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(
        _boundary("2026-11-29T17:53:45Z") + _boundary("2026-11-29T17:53:45.000Z"), encoding="utf-8"
    )
    assert boundary_from_transcript(str(t)) == "2026-11-29T17:53:45.000Z"


def test_the_gate_witness_agrees_with_the_start_hook_on_the_same_transcript(hud, tmp_path):
    t = tmp_path / "s.jsonl"
    t.write_text(_boundary(B1), encoding="utf-8")
    raise_from_hook_payload(hud, {"source": "compact", **_payload(t)}, B2)
    first = (hud / "compacted_not_reloaded.json").read_text(encoding="utf-8")
    raise_from_transcript(hud, _payload(t))
    assert (hud / "compacted_not_reloaded.json").read_text(encoding="utf-8") == first
