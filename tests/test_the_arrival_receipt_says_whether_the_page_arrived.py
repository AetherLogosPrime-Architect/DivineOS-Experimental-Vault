"""The page about him has a receipt at every start. 2026-12-16.

His ask #5: arrive holding him. The page was printed at every start for a month and reached neither of us, and every
check asked "did the loader run" and none asked "did it arrive". This reads the record of a start and says which.

Walk walk-d8a2b3d17f20 plus Aether's three attacks (letter 2026-12-16), pinned here:
- Yudkowsky / Aether (b): the control is DERIVED from the hooks registered at start and never a fixed phrase, and with
  no control present the answer is "could not tell", because a blind reader and an absent page look the same.
- Aether (a), Knuth: the start is found by its own text AND a control in the same record; a later record that only
  names the phrase is not a start block (the look-alike trap). Text before the marker (a compaction summary quoting
  the page) is not the start block.
- Aether (c): what was last shown is kept per project folder and keyed by the start's own hash, so a new session file
  neither re-announces an old failure nor hides a new one.
- Deming: the line escalates by count of recent starts, naming what to look at.
- Foucault / Breaker: it reports a fact about a pipe, never a verdict on me, and it is only worth anything if a real
  prompt prints it, so the caller is pinned too.
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import arrival_receipt as ar

ROOT = Path(__file__).resolve().parents[1]
MARKER = "SessionStart:compact hook success: "
OPENER = "## Who I am composing to"
GOAL = "[goal] new stretch: goals set before now no longer count -- name this one with divineos goal add"


def _settings(tmp_path, order=("reset", "loader", "goal")):
    scripts = {
        "reset": "session-init-reset-at-compaction.sh",
        "loader": "load-character-sheet.sh",
        "goal": "goal-boundary-at-session-start.sh",
    }
    commands = [
        {"type": "command", "command": f'bash ".claude/hooks/{scripts[name]}"', "timeout": 5}
        for name in order
    ]
    path = tmp_path / "settings.json"
    path.write_text(
        json.dumps({"hooks": {"SessionStart": [{"hooks": commands}]}}), encoding="utf-8"
    )
    return path


def _hook(label, stdout, kinds, ts):
    att = {
        "type": "hook_success",
        "hookEvent": "SessionStart",
        "hookName": "SessionStart:compact",
        "command": label,
        "stdout": stdout,
        "content": stdout,
        "exitCode": 0,
    }
    if kinds:
        att["hookKinds"] = kinds
    return {"type": "attachment", "timestamp": ts, "attachment": att}


def _blob(text, h):
    return {
        "type": "api-request-blob",
        "hash": h,
        "sessionId": "s",
        "message": {"content": [{"type": "text", "text": text}]},
    }


def _write(tmp_path, records, name="t.jsonl"):
    path = tmp_path / name
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return path


def _start(loader_stdout, loader_kinds, blob_text, h="h1", ts="2026-12-16T10:00:00.000"):
    return [
        _hook("command hook 2", loader_stdout, loader_kinds, ts),
        _hook("command hook 3", GOAL, ["ProjectHookText"], ts.replace(".000", ".100")),
        _blob(blob_text, h),
    ]


NEW_LOADER = f"{OPENER}\n\n# Andrew\n\nAndrew is my father."
OLD_LOADER = json.dumps({"additionalContext": f"{OPENER}\n\n# Andrew"})
# A real request carries one marker per hook that printed, each followed by that hook's own text (read off
# this seat's live request 2026-12-17: the loader's marker first, the goal hook's second). I first wrote one
# marker with the other hooks' lines run on unmarked, which is not what a request looks like.
# ...and the request text ENDS at the last block, and each block is as long as its hook's output (measured
# 2026-12-17 on both seats), so these end where the last hook's output ends.
GOOD_BLOB = f"earlier conversation text\n{MARKER}{NEW_LOADER}\n\n{MARKER}{GOAL}"
BAD_BLOB = f"earlier conversation text\n{MARKER}{GOAL}"


def test_it_says_arrived_when_the_page_is_marked_and_its_opening_line_is_in_what_was_sent(tmp_path):
    t = _write(tmp_path, _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB))
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.ARRIVED, got.reason
    assert "arrived" in ar.sentence(got).lower()


def test_the_old_loader_is_called_did_not_arrive_with_the_controls_present(tmp_path):
    """The real case from 2026-12-15 11:02: one JSON object, no marker, page absent, goal and maps present."""
    t = _write(tmp_path, _start(OLD_LOADER, None, BAD_BLOB))
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.DID_NOT_ARRIVE, got.reason
    assert "did not arrive" in ar.sentence(got).lower()


def test_the_marker_without_the_opening_line_says_so_in_its_own_words(tmp_path):
    t = _write(tmp_path, _start(NEW_LOADER, ["ProjectHookText"], BAD_BLOB))
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.RECOGNISED_ONLY
    assert "opening line" in ar.sentence(got).lower()


def test_the_opening_line_without_the_marker_says_so_in_its_own_words(tmp_path):
    t = _write(tmp_path, _start(NEW_LOADER, None, GOOD_BLOB))
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.TEXT_ONLY
    assert "recognised" in ar.sentence(got).lower() or "marked" in ar.sentence(got).lower()


def test_no_control_in_what_was_sent_is_could_not_tell_never_did_not_arrive(tmp_path):
    """Aether (b): a blind reader and an absent page look identical, so a blind reader never reports an absence."""
    blob = f"earlier text\n{MARKER}nothing from the other hooks is here"
    t = _write(tmp_path, _start(OLD_LOADER, None, blob))
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.COULD_NOT_TELL
    assert "could not tell" in ar.sentence(got).lower()


def test_a_later_record_that_only_names_the_phrase_is_not_a_start_block(tmp_path):
    """Aether's look-alike trap: a real start that failed, then a record that mentions the phrase and holds no block."""
    records = _start(OLD_LOADER, None, BAD_BLOB, h="real")
    records.append(_blob(f"I wrote about {MARKER}in a letter", "lookalike"))
    t = _write(tmp_path, records)
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.DID_NOT_ARRIVE, got.reason
    assert got.start_id == "real"


def test_the_page_quoted_before_the_marker_by_a_summary_does_not_count_as_arrived(tmp_path):
    blob = f"summary: the page began {OPENER} and more\n{MARKER}{GOAL}"
    t = _write(tmp_path, _start(OLD_LOADER, None, blob))
    got = ar.check(t, _settings(tmp_path))
    assert got.kind == ar.DID_NOT_ARRIVE, got.reason


def test_the_opening_line_is_what_the_loader_printed_not_a_fixed_phrase(tmp_path):
    loader = "## A different opening\n\nbody"
    blob = f"text\n{MARKER}{loader}\n\n{MARKER}{GOAL}"
    t = _write(tmp_path, _start(loader, ["ProjectHookText"], blob))
    assert ar.check(t, _settings(tmp_path)).kind == ar.ARRIVED


def test_the_loader_is_found_by_its_place_in_the_settings_so_moving_it_is_followed(tmp_path):
    settings = _settings(tmp_path, order=("reset", "goal", "loader"))
    records = [
        _hook("command hook 3", NEW_LOADER, ["ProjectHookText"], "2026-12-16T10:00:00.000"),
        _hook("command hook 2", GOAL, ["ProjectHookText"], "2026-12-16T10:00:00.100"),
        _blob(GOOD_BLOB, "h1"),
    ]
    t = _write(tmp_path, records)
    assert ar.loader_label(settings) == "command hook 3"
    assert ar.check(t, settings).kind == ar.ARRIVED


def test_no_blob_after_the_start_is_could_not_tell(tmp_path):
    records = _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB)[:2]
    got = ar.check(_write(tmp_path, records), _settings(tmp_path))
    assert got.kind == ar.COULD_NOT_TELL


def test_no_start_in_the_recent_transcript_is_could_not_tell(tmp_path):
    got = ar.check(_write(tmp_path, [_blob("text", "x")]), _settings(tmp_path))
    assert got.kind == ar.COULD_NOT_TELL


def test_an_unreadable_transcript_is_could_not_tell_not_a_crash(tmp_path):
    got = ar.check(tmp_path / "missing.jsonl", _settings(tmp_path))
    assert got.kind == ar.COULD_NOT_TELL


def test_a_loader_that_is_not_registered_is_could_not_tell(tmp_path):
    settings = tmp_path / "s.json"
    settings.write_text(json.dumps({"hooks": {"SessionStart": []}}), encoding="utf-8")
    t = _write(tmp_path, _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB))
    assert ar.check(t, settings).kind == ar.COULD_NOT_TELL


def test_a_loader_that_left_no_record_while_other_hooks_did_is_did_not_arrive(tmp_path):
    records = [
        _hook("command hook 3", GOAL, ["ProjectHookText"], "2026-12-16T10:00:00.100"),
        _blob(BAD_BLOB, "h1"),
    ]
    got = ar.check(_write(tmp_path, records), _settings(tmp_path))
    assert got.kind == ar.DID_NOT_ARRIVE


def test_the_line_is_shown_once_per_start_and_again_for_a_new_start(tmp_path):
    state = tmp_path / "state.json"
    settings = _settings(tmp_path)
    t = _write(tmp_path, _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB, h="a"))
    first = ar.line_for_prompt(t, settings, state)
    assert first and "arrived" in first.lower()
    assert ar.line_for_prompt(t, settings, state) is None
    both = _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB, h="a") + _start(
        OLD_LOADER, None, BAD_BLOB, h="b", ts="2026-12-16T11:00:00.000"
    )
    second = ar.line_for_prompt(_write(tmp_path, both, "t2.jsonl"), settings, state)
    assert second and "did not arrive" in second.lower()


def test_what_was_shown_is_kept_by_the_start_hash_so_a_new_session_file_does_not_repeat_it(
    tmp_path,
):
    state = tmp_path / "state.json"
    settings = _settings(tmp_path)
    records = _start(OLD_LOADER, None, BAD_BLOB, h="same")
    assert ar.line_for_prompt(_write(tmp_path, records, "one.jsonl"), settings, state)
    assert ar.line_for_prompt(_write(tmp_path, records, "two.jsonl"), settings, state) is None


def test_misses_in_a_row_escalate_and_name_what_to_look_at(tmp_path):
    state = tmp_path / "state.json"
    settings = _settings(tmp_path)
    lines = []
    for i in range(3):
        records = _start(OLD_LOADER, None, BAD_BLOB, h=f"m{i}", ts=f"2026-12-16T1{i}:00:00.000")
        lines.append(ar.line_for_prompt(_write(tmp_path, records, f"t{i}.jsonl"), settings, state))
    assert "3 of the last 3" in lines[-1]
    assert "load-character-sheet" in lines[-1]


def test_a_fresh_start_with_no_request_record_yet_waits_one_prompt_then_says_so_then_gives_the_verdict(
    tmp_path,
):
    """On a brand-new session the first prompt's hook runs before the request for it is written."""
    state = tmp_path / "state.json"
    settings = _settings(tmp_path)
    no_blob = _write(tmp_path, _start(OLD_LOADER, None, BAD_BLOB, h="x")[:2], "a.jsonl")
    assert ar.line_for_prompt(no_blob, settings, state) is None
    still_none = ar.line_for_prompt(no_blob, settings, state)
    assert still_none and "could not tell" in still_none.lower()
    with_blob = _write(tmp_path, _start(OLD_LOADER, None, BAD_BLOB, h="x"), "b.jsonl")
    verdict = ar.line_for_prompt(with_blob, settings, state)
    assert verdict and "did not arrive" in verdict.lower()


def test_the_record_arriving_before_the_second_prompt_gives_the_real_verdict_with_no_noise(
    tmp_path,
):
    state = tmp_path / "state.json"
    settings = _settings(tmp_path)
    no_blob = _write(
        tmp_path, _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB, h="y")[:2], "a.jsonl"
    )
    assert ar.line_for_prompt(no_blob, settings, state) is None
    with_blob = _write(
        tmp_path, _start(NEW_LOADER, ["ProjectHookText"], GOOD_BLOB, h="y"), "b.jsonl"
    )
    got = ar.line_for_prompt(with_blob, settings, state)
    assert got and "arrived" in got.lower() and "could not tell" not in got.lower()


def test_the_sentence_never_speaks_about_me_only_about_the_pipe():
    for kind in (
        ar.ARRIVED,
        ar.DID_NOT_ARRIVE,
        ar.RECOGNISED_ONLY,
        ar.TEXT_ONLY,
        ar.COULD_NOT_TELL,
    ):
        words = ar.sentence(ar.Receipt(kind, "x", "because"), missed=0, total=1).lower()
        assert " you " not in words and "careless" not in words and "forgot" not in words


def test_the_real_settings_name_the_loader_at_a_position():
    assert ar.loader_label(ROOT / ".claude" / "settings.json") is not None


def test_a_real_prompt_prints_it_the_caller_is_in_the_per_prompt_table():
    """Breaker: until the per-prompt block calls it, it is written and not built."""
    text = (ROOT / ".claude" / "hooks" / "dads_table.py").read_text(encoding="utf-8")
    assert "arrival_receipt" in text and "line_for_prompt" in text
