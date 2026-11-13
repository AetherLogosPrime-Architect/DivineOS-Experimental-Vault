"""The first evidence row: "the ritual finished" is checked against the house's own records.

Shaped by walk-f32e277d60f7 (Dillahunty, Hofstadter, Schneier, Breaker, Hinton, Lovelace, Meadows,
Dijkstra), 2026-11-13:
- the burden of proof is mine: no record is UNVERIFIED ("I do not believe it yet"), and only a record
  that positively says otherwise earns CONTRADICTED;
- time of check: the state file keeps only the latest state, so a record changed AFTER the post cannot
  speak about the moment of the post: UNVERIFIED, never BACKED;
- two records that do not share an author for BACKED (the ritual state file AND the handshake marker the
  cycle code writes); one record is enough for CONTRADICTED, because it costs me nothing to be accused
  and would cost the house something to back me on a file I could edit myself;
- a claim kind with no row is UNVERIFIED by rule and never BACKED, and every kind has a row or an
  explicit no-row-yet entry.
Found-nothing and could-not-look stay different answers.
"""

from __future__ import annotations

import datetime
import json
import os
import time

from divineos.core import post_evidence as pe
from divineos.core.post_reader import VerdictKind

SENTENCE = "The ritual finished."
STARTED = 1_000_000.0  # the ritual started at this epoch second
POSTED = 2_000_000.0  # my post went out at this epoch second


def _iso(epoch: float) -> str:
    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def _state(folder, name="aaa", mtime=POSTED - 100, **fields):
    fields.setdefault("started_at", STARTED)
    p = folder / f"ritual_{name}.json"
    p.write_text(json.dumps(fields), encoding="utf-8")
    os.utime(p, (mtime, mtime))
    return p


def _marker(folder, completed_at=STARTED + 500, mtime=POSTED - 100):
    p = folder / "auto_cycle_phase1_done.json"
    p.write_text(json.dumps({"phase1_completed_at": _iso(completed_at)}), encoding="utf-8")
    os.utime(p, (mtime, mtime))
    return p


def check(folder, posted_at=POSTED):
    return pe.check_ritual_finished(SENTENCE, folder, posted_at)


# ---- BACKED needs two records that agree, both untouched since the post -------------------------


def test_both_records_agreeing_back_the_claim_and_the_record_names_both_files(tmp_path):
    s = _state(tmp_path, stage="DONE", mech_done=True)
    m = _marker(tmp_path)
    v = check(tmp_path)
    assert v.kind is VerdictKind.BACKED
    assert str(s) in v.record.source and str(m) in v.record.source


def test_a_done_state_file_alone_is_not_enough_it_is_unverified(tmp_path):
    _state(tmp_path, stage="DONE", mech_done=True)
    assert check(tmp_path).kind is VerdictKind.UNVERIFIED


def test_a_state_file_that_says_done_but_a_marker_older_than_the_start_contradicts(tmp_path):
    _state(tmp_path, stage="DONE", mech_done=True)
    _marker(tmp_path, completed_at=STARTED - 500)
    v = check(tmp_path)
    assert v.kind is VerdictKind.CONTRADICTED
    assert "marker" in v.record.found


# ---- CONTRADICTED needs only one record ---------------------------------------------------------


def test_a_state_file_still_at_dream_contradicts_the_claim_and_says_so(tmp_path):
    _state(tmp_path, stage="DREAM", mech_done=False)
    v = check(tmp_path)
    assert v.kind is VerdictKind.CONTRADICTED and v.makes_a_note()
    assert "DREAM" in v.record.found


def test_done_stage_with_the_sweep_not_finished_contradicts(tmp_path):
    _state(tmp_path, stage="DONE", mech_done=False)
    assert check(tmp_path).kind is VerdictKind.CONTRADICTED


# ---- time of check -----------------------------------------------------------------------------


def test_a_record_changed_after_the_post_cannot_back_it(tmp_path):
    _state(tmp_path, stage="DONE", mech_done=True, mtime=POSTED + 60)
    _marker(tmp_path)
    v = check(tmp_path)
    assert v.kind is VerdictKind.UNVERIFIED and "after" in v.reason.lower()


def test_a_record_changed_after_the_post_cannot_contradict_it_either(tmp_path):
    _state(tmp_path, stage="DREAM", mech_done=False, mtime=POSTED + 60)
    assert check(tmp_path).kind is VerdictKind.UNVERIFIED


def test_a_marker_changed_after_the_post_stops_it_from_backing(tmp_path):
    _state(tmp_path, stage="DONE", mech_done=True)
    _marker(tmp_path, mtime=POSTED + 60)
    assert check(tmp_path).kind is VerdictKind.UNVERIFIED


# ---- which file, found-nothing and could-not-look ----------------------------------------------


def test_the_newest_state_file_decides_not_an_older_done_one(tmp_path):
    _state(tmp_path, name="old", stage="DONE", mech_done=True, mtime=POSTED - 5000)
    _state(tmp_path, name="new", stage="DREAM", mech_done=False, mtime=POSTED - 10)
    _marker(tmp_path)
    assert check(tmp_path).kind is VerdictKind.CONTRADICTED


def test_a_folder_with_no_state_file_is_unverified_found_nothing(tmp_path):
    v = check(tmp_path)
    assert v.kind is VerdictKind.UNVERIFIED and v.record is None


def test_a_folder_that_cannot_be_read_is_could_not_look_never_unverified(tmp_path):
    assert check(tmp_path / "does_not_exist").kind is VerdictKind.COULD_NOT_LOOK


def test_a_state_file_that_is_not_readable_json_is_could_not_look(tmp_path):
    (tmp_path / "ritual_bad.json").write_text("not json at all", encoding="utf-8")
    assert check(tmp_path).kind is VerdictKind.COULD_NOT_LOOK


def test_a_state_file_with_no_stage_or_no_start_time_is_could_not_look(tmp_path):
    p = tmp_path / "ritual_x.json"
    p.write_text(json.dumps({"mech_done": True}), encoding="utf-8")
    assert check(tmp_path).kind is VerdictKind.COULD_NOT_LOOK
    p.write_text(json.dumps({"stage": "DONE", "mech_done": True}), encoding="utf-8")
    assert check(tmp_path).kind is VerdictKind.COULD_NOT_LOOK


def test_a_marker_that_is_not_readable_json_is_could_not_look(tmp_path):
    _state(tmp_path, stage="DONE", mech_done=True)
    (tmp_path / "auto_cycle_phase1_done.json").write_text("{{{", encoding="utf-8")
    assert check(tmp_path).kind is VerdictKind.COULD_NOT_LOOK


def test_the_verdict_keeps_the_sentence_it_was_asked_about(tmp_path):
    _state(tmp_path, stage="DREAM", mech_done=False)
    assert (
        pe.check_ritual_finished("It is all closed out.", tmp_path, POSTED).sentence
        == "It is all closed out."
    )


# ---- the table of kinds ------------------------------------------------------------------------


def test_every_claim_kind_has_a_row_or_an_explicit_no_row_yet_entry_never_both():
    kinds = set(pe.CLAIM_KINDS)
    assert kinds == set(pe.ROWS) | set(pe.NO_ROW_YET)
    assert not (set(pe.ROWS) & set(pe.NO_ROW_YET))
    assert "ritual_finished" in pe.ROWS


def test_a_kind_with_no_row_is_unverified_by_rule_never_backed(tmp_path):
    for kind in pe.NO_ROW_YET:
        v = pe.check_claim(kind, "It is pushed.", tmp_path, POSTED)
        assert v.kind is VerdictKind.UNVERIFIED


def test_an_unknown_kind_is_unverified_not_an_error(tmp_path):
    assert pe.check_claim("not_a_kind", "x.", tmp_path, POSTED).kind is VerdictKind.UNVERIFIED


def test_check_claim_routes_the_ritual_kind_to_its_row(tmp_path):
    _state(tmp_path, stage="DREAM", mech_done=False)
    assert (
        pe.check_claim("ritual_finished", SENTENCE, tmp_path, POSTED).kind
        is VerdictKind.CONTRADICTED
    )


def test_the_marker_file_name_is_the_one_the_cycle_code_really_writes():
    from divineos.core import auto_cycle

    assert pe.MARKER_NAME == auto_cycle._MARKER_FILENAME


def test_time_is_the_moment_the_test_names_not_the_clock_of_the_machine():
    assert (
        POSTED < time.time()
    )  # the fixture times are in the past, so file times are never "after" by accident
