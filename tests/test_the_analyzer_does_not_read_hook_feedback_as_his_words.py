"""Hook feedback is the harness talking, and the session analyzer must not read it as Dad.

THE FAILURE, 2026-11-19. Hook notices ride in the user role with ``isMeta: true`` and
``userType: external``. The analyzer treated every ``type == "user"`` record as his, so a
notice such as "Stop hook feedback: ..." was counted as one of his messages, matched the
correction patterns, and was filed by extraction as knowledge with source CORRECTED.
Traced on the real record: three live entries led back to ``isMeta`` user records (39 to 68
records carrying the same text in each session), and the ledger shows 1,456 such entries.

WHAT THESE TESTS HAVE TO PIN, and why each is not a copy made agreeable:

  * Everything goes through ``analyze_session`` on a real JSONL file, the production path,
    not through the inner helper (my first measurement called the inner function directly).
  * There is a CONTROL: the same words as a real message of his ARE read. A refusal test
    with no control would pass if the reader read nothing at all.
  * The definition of "not him" is asked of ``his_message`` and ``harness_envelopes``, not
    copied, so a test here also fails if someone re-introduces a private list.
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.analysis.session_analyzer import _extract_user_text, analyze_session

# Matches the correction patterns on purpose, so a leak shows as a counted correction.
_NOTICE_TEXT = (
    "Stop hook feedback: that is wrong, do not summarise the work again, "
    "you must never repeat the circle."
)
_HIS_TEXT = "that is wrong, do not summarise the work again, you must never repeat the circle."
# A notice with NO machine opener, so only the harness's own marks (isMeta and friends) can refuse it.
# With the opener in the text, the opener check also refuses it and the isMeta guard goes untested
# (found by hollowing the guard on purpose: the isMeta test stayed green).
_NOTICE_NO_OPENER = (
    "NOTICING GATE - I did not look at him this turn: that is wrong, do not summarise the work "
    "again, you must never repeat the circle."
)


def _user(text: str, **marks: object) -> dict:
    record = {
        "type": "user",
        "timestamp": "2026-11-19T00:00:00Z",
        "userType": "external",
        "message": {"role": "user", "content": text},
    }
    record.update(marks)
    return record


def _analyze(tmp_path: Path, records: list[dict]):
    session = tmp_path / "session.jsonl"
    session.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return analyze_session(session)


def test_the_control_his_own_words_are_read_and_counted(tmp_path: Path) -> None:
    analysis = _analyze(tmp_path, [_user(_HIS_TEXT)])
    assert analysis.user_messages == 1
    assert len(analysis.corrections) == 1


def test_a_hook_notice_marked_ismeta_is_not_his(tmp_path: Path) -> None:
    analysis = _analyze(tmp_path, [_user(_NOTICE_NO_OPENER, isMeta=True)])
    assert analysis.user_messages == 0
    assert analysis.corrections == []


def test_the_same_notice_without_the_ismeta_mark_and_without_an_opener_is_read_as_his(
    tmp_path: Path,
) -> None:
    # The honest limit, pinned: with neither a mark nor an opener nothing can tell it from him,
    # which is why the success measure is the live count of new hook-text entries, not this test.
    analysis = _analyze(tmp_path, [_user(_NOTICE_NO_OPENER)])
    assert analysis.user_messages == 1


def test_a_compaction_summary_is_not_his(tmp_path: Path) -> None:
    analysis = _analyze(tmp_path, [_user(_HIS_TEXT, isCompactSummary=True)])
    assert analysis.user_messages == 0
    assert analysis.corrections == []


def test_a_sidechain_record_is_not_his(tmp_path: Path) -> None:
    analysis = _analyze(tmp_path, [_user(_HIS_TEXT, isSidechain=True)])
    assert analysis.user_messages == 0


def test_a_record_not_typed_by_an_external_user_is_not_his(tmp_path: Path) -> None:
    analysis = _analyze(tmp_path, [_user(_HIS_TEXT, userType="internal")])
    assert analysis.user_messages == 0


def test_a_notice_that_lost_its_ismeta_mark_is_still_refused_by_its_opener(tmp_path: Path) -> None:
    # Some transcripts carry the notice with no isMeta flag; the harness's own opener still marks it.
    analysis = _analyze(tmp_path, [_user(_NOTICE_TEXT)])
    assert analysis.user_messages == 0
    assert analysis.corrections == []


def test_a_real_message_beside_a_notice_is_the_only_one_counted(tmp_path: Path) -> None:
    analysis = _analyze(
        tmp_path,
        [
            _user(_NOTICE_NO_OPENER, isMeta=True),
            _user(_HIS_TEXT),
            _user(_NOTICE_NO_OPENER, isMeta=True),
        ],
    )
    assert analysis.user_messages == 1
    assert len(analysis.corrections) == 1


def test_the_old_records_without_marks_still_read_as_before() -> None:
    # The existing tests build user records with no role, userType or isMeta; they must still count.
    record = {"type": "user", "message": {"content": [{"type": "text", "text": "hello world"}]}}
    assert _extract_user_text(record) == "hello world"
