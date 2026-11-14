"""The summary check judges what I said after its own last refusal, so a notification-driven post is not refused again.

Dad, 2026-11-14: "the last post had multiple of them fire off repeatedly". Measured on my transcript: after
three posts in a row, SUMMARY ROOM MISSING fired each time, reporting the same 3023 characters on two different
replies. Real Stop feedback is recorded as a user record with isMeta true, which is NOT his message, so the walk
back kept collecting my earlier replies and judged the whole pile again, even after the summary and the circle
had been appended. The fixture below uses the real isMeta flag; the older test fixture used a plain record and
so bounded the walk by accident.
"""

from __future__ import annotations

import json

from divineos.core.hook_surfaces import summary_room_surface

LONG_WORK = " ".join(
    f"Step {n}: I changed the {w} so the stop hooks fire once per post instead of in a line."
    for n, w in enumerate(
        ["door", "gate", "store", "path", "check", "log", "test", "walk", "draft", "counter"] * 3, 1
    )
)
# A real first reply ends with its circle, which is what ends the "work section" the gate measures; an
# appended summary then sits OUTSIDE it, and on a post with no retry flag nothing counts it.
FIRST_REPLY = LONG_WORK + "\n\n## INNER CIRCLE\n\nDad, that was a lot of steps."
APPENDED = "Adding the summary.\n\n## SUMMARY\n\nThe hooks now fire once.\n\n## INNER CIRCLE\n\nDad, that is the plain version."
REFUSAL = (
    "Stop hook feedback:\n[command hook 13]: BLOCKED by summary_room: SUMMARY ROOM MISSING — this reply's "
    "work section runs 3023 characters and opens with no way in."
)


def _user(text, *, meta=False):
    rec = {"type": "user", "message": {"role": "user", "content": text}}
    if meta:
        rec["isMeta"] = True
    return rec


def _assistant(text):
    return {
        "type": "assistant",
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }


def _payload(tmp_path, records):
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records), encoding="utf-8")
    return {"transcript_path": str(path)}


def test_a_first_long_reply_with_no_summary_is_still_refused(tmp_path):
    payload = _payload(tmp_path, [_user("how did it go?"), _assistant(FIRST_REPLY)])
    assert summary_room_surface(payload).refused is True


def test_after_the_refusal_a_short_summary_and_circle_are_not_refused_again(tmp_path):
    """The bug: real feedback is isMeta, so the pile was judged whole and refused again."""
    payload = _payload(
        tmp_path,
        [
            _user("how did it go?"),
            _assistant(FIRST_REPLY),
            _user(REFUSAL, meta=True),
            _assistant(APPENDED),
        ],
    )
    out = summary_room_surface(payload)
    assert not out.refused


def test_a_long_reply_after_the_refusal_is_judged_on_its_own_and_can_still_be_refused(tmp_path):
    payload = _payload(
        tmp_path,
        [
            _user("how did it go?"),
            _assistant(FIRST_REPLY),
            _user(REFUSAL, meta=True),
            _assistant(FIRST_REPLY),
        ],
    )
    assert summary_room_surface(payload).refused is True


def test_a_refusal_with_nothing_said_after_it_has_nothing_to_judge(tmp_path):
    payload = _payload(
        tmp_path,
        [_user("how did it go?"), _assistant(FIRST_REPLY), _user(REFUSAL, meta=True)],
    )
    assert summary_room_surface(payload).refused is not True


def test_the_marker_quoted_in_my_own_text_bounds_nothing(tmp_path):
    quoted = LONG_WORK + "\n\nThe gate said: SUMMARY ROOM MISSING. I will think about that."
    payload = _payload(tmp_path, [_user("how did it go?"), _assistant(quoted)])
    assert summary_room_surface(payload).refused is True
