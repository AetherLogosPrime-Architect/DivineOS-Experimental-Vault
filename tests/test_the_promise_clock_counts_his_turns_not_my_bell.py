"""The promise clock counts his messages and timer wakes, never my own doorbell finishing.

Dad, 2026-11-13: wait about five turns, then remind me. What shipped counted every turn start the harness
stamped, and a task-notification is one, so every doorbell re-arm and every letter wake aged a promise.
Measured 2026-11-18 over 256 re-dates of the same promise (draft: the_promise_reminder_counts_his_messages_not_my_
own_bell_draft_2026-11-17.md, "Test 0 result"): 41% of the stamped starts between re-dates were notices, and under
the old rule all 256 fell due while under this one 133 would have. Half the nagging was my own bell.

Pinned here:
- one definition of a turn start, ``promise_markers.is_turn_start``: human or scheduled, by the harness stamp,
  never by words;
- ``turn_index`` and the real recorder hook both use it, so the transcript count and the live clock cannot
  disagree (the module's own promise: one definition of a marker's age);
- a day of nothing but notices never makes a promise due, and five of his messages always do;
- the switch is clean: appended turns on top of a bookmark that already holds an old-unit total move the running
  clock by his starts only, with no freeze and no jump (walk-b3b88ecc605a, Dillahunty: a claim of "no migration
  needed" is proved, not stated).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from divineos.core import promise_markers as pm
from divineos.core import promise_transcript as pt

REPO = Path(__file__).resolve().parents[1]
HOOK = REPO / ".claude" / "hooks" / "promise-reach-detector.sh"


def _user(origin: str | None) -> dict:
    rec: dict = {"type": "user", "message": {"role": "user", "content": "x"}}
    if origin:
        rec["turnOrigin"] = origin
    return rec


ASSISTANT = {"type": "assistant", "message": {"role": "assistant", "content": []}}


def test_a_turn_start_is_his_message_or_a_timer_wake_and_never_my_own_bell():
    assert pm.is_turn_start(_user("human"))
    assert pm.is_turn_start(_user("scheduled"))
    assert not pm.is_turn_start(_user("task_notification"))
    # Controls: an unstamped record, an unknown stamp and an assistant record are not turn starts either, so a
    # pass is not "everything counts".
    assert not pm.is_turn_start(_user(None))
    assert not pm.is_turn_start(_user("weird-new-kind"))
    assert not pm.is_turn_start(ASSISTANT)


def test_turn_index_counts_him_and_the_timer_and_not_seven_bell_wakes():
    records = [_user("human")] + [_user("task_notification")] * 7 + [_user("scheduled")]
    assert pm.turn_index(records) == 2


def test_a_day_of_only_notices_never_makes_a_promise_due_and_five_of_his_messages_always_do():
    marker = pm.Marker("promise_x.json", {"turn_index": 0})
    only_notices = [_user("task_notification")] * 40
    assert pm.due([marker], pm.turn_index(only_notices)) == []
    five_of_his = [_user("human")] * 5
    assert pm.due([marker], pm.turn_index(five_of_his)) == [marker]
    # Boundary both ways: four of his is not yet due.
    assert pm.due([marker], pm.turn_index([_user("human")] * 4)) == []


def test_the_switch_is_clean_an_old_unit_total_then_new_turns_move_the_clock_by_his_starts_only(
    tmp_path,
):
    """The live clock is incremental: a bookmark holds a running total, read_new adds only what was appended,
    advance_turn_now adds only the growth since the last Stop. A bookmark written under the OLD rule holds a big
    total that counted notices; appending four notices and two of his messages must now move the clock by two."""
    transcript = tmp_path / "s.jsonl"
    first = [_user("human"), ASSISTANT] * 3 + [_user("task_notification"), ASSISTANT] * 5
    transcript.write_text("\n".join(json.dumps(r) for r in first) + "\n", encoding="utf-8")
    bookmark = tmp_path / "bookmark.json"
    # Under the old rule this total was 8 (3 his + 5 notices); stand in for it directly, as a bookmark would hold.
    bookmark.write_text(
        json.dumps({"file": transcript.name, "offset": transcript.stat().st_size, "turns": 8}),
        encoding="utf-8",
    )
    folder = tmp_path / "markers"
    assert pm.advance_turn_now(folder, transcript.name, 8) == 8

    more = [_user("task_notification"), ASSISTANT] * 4 + [_user("human"), ASSISTANT] * 2
    with transcript.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(json.dumps(r) for r in more) + "\n")
    result = pt.read_new(transcript, bookmark, pm.is_turn_start)
    assert result.reset is False
    assert result.turns_total == 10, (
        "four notices must not add; two of his messages add two to the old total 8"
    )
    assert pm.advance_turn_now(folder, transcript.name, result.turns_total) == 10


def _bash() -> str | None:
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


BASH = _bash()


@pytest.mark.skipif(
    not HOOK.exists() or BASH is None,
    reason="hook or a POSIX bash absent here -- could-not-look, which is not a pass",
)
def test_the_real_recorder_hook_moves_its_clock_by_his_turns_and_not_by_notices(tmp_path):
    """The hook is the live counter. One of his messages, six bell notices and one timer wake must move the
    running clock by two, through the real hook and a real transcript file, not a stand-in for either."""
    home = tmp_path / "home"
    (home / ".divineos-aria").mkdir(parents=True)
    rows = [_user("human"), ASSISTANT]
    for _ in range(6):
        rows += [_user("task_notification"), ASSISTANT]
    rows += [_user("scheduled"), ASSISTANT]
    transcript = tmp_path / "session.jsonl"
    transcript.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("HOME", "USERPROFILE")}
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["DIVINEOS_HOME"] = str(home / ".divineos-aria")
    done = subprocess.run(
        [BASH, str(HOOK)],
        input=json.dumps({"transcript_path": str(transcript)}).encode(),
        capture_output=True,
        env=env,
        cwd=REPO,
        timeout=120,
        check=False,
    )
    assert done.returncode == 0, done.stderr.decode("utf-8", "replace")
    folder = home / ".divineos-aria" / "promise_markers"
    assert pm.turn_now(folder) == 2, "the live clock counted notices as turns"
