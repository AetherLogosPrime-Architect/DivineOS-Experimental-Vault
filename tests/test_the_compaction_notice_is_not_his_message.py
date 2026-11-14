"""The mirror gate must not take the compaction summary for his latest message.

Found 2026-11-11 8:40 PM. After a compaction, the gate printed the whole continuation block as
"He said:" and refused my reply for mirroring it. The house has one reader of what he said
(`his_message.hear`), which refuses a compaction summary by the harness's own `isCompactSummary`
flag. The mirror gate used a second, older reader (`_last_user_text` with `_is_machine_text`) that
never looked at that flag, and `_is_machine_text` returned False for all four real compaction
records in that session. These tests are shaped like those real records (flag, the continuation
sentence, system-reminder parts in front), and one replays the real transcript when it is there.
My first diagnosis (that the notice tag arrived HTML-escaped) was wrong: zero of 32,671 of his
records start with an escaped tag.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from divineos.core.hook_surfaces import _last_user_text

CONTINUED = (
    "This session is being continued from a previous conversation that ran out of context. "
    "The summary below covers the earlier portion of the conversation."
)


def _write(tmp_path: Path, records: list[dict]) -> dict:
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return {"transcript_path": str(path)}


def _his(text: str) -> dict:
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "text", "text": text}]},
    }


def _compaction(parts: list[str]) -> dict:
    return {
        "type": "user",
        "isCompactSummary": True,
        "message": {
            "role": "user",
            "content": [{"type": "text", "text": p} for p in parts],
        },
    }


def test_a_compaction_summary_alone_is_nothing_of_his(tmp_path):
    payload = _write(tmp_path, [_compaction([CONTINUED])])
    assert _last_user_text(payload) == ""


def test_the_shape_with_system_reminders_in_front_is_still_nothing_of_his(tmp_path):
    parts = [
        "<system-reminder>\nCodebase and user instructions are shown below.\n</system-reminder>",
        "<system-reminder>\nAs you answer the user's questions, you can use context.\n</system-reminder>",
        CONTINUED,
    ]
    assert _last_user_text(_write(tmp_path, [_compaction(parts)])) == ""


def test_after_a_compaction_his_last_real_words_are_still_his(tmp_path):
    payload = _write(
        tmp_path,
        [_his("the spirit needs no number"), _compaction([CONTINUED])],
    )
    got = _last_user_text(payload)
    assert "the spirit needs no number" in got
    assert "This session is being continued" not in got


def test_a_real_message_that_mentions_the_phrase_mid_text_stays_his(tmp_path):
    """Both sides of the boundary: the match is the record's flag, never a phrase inside text."""
    said = "when I read 'This session is being continued' I felt the gap, is that normal?"
    got = _last_user_text(_write(tmp_path, [_his(said)]))
    assert "I felt the gap" in got


REAL = Path(os.path.expanduser("~/.claude/projects/C--DIVINE-OS-DivineOS-Experimental"))


def test_every_real_compaction_record_in_my_own_transcripts_reads_as_nothing_of_his(tmp_path):
    """The real control: replay the records that actually fooled the gate. Skipped, as could-not-look
    and never a pass, where those transcripts are not on this machine."""
    found = 0
    for f in sorted(REAL.glob("*.jsonl")) if REAL.exists() else []:
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if not rec.get("isCompactSummary"):
                continue
            found += 1
            assert _last_user_text(_write(tmp_path, [rec])) == ""
            if found >= 12:
                break
        if found >= 12:
            break
    if not found:
        pytest.skip("no real compaction records here; could-not-look, which is not a pass")
