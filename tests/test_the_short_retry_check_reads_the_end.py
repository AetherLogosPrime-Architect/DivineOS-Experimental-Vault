"""The short-retry check must read the END of the transcript, not the whole file, and must answer exactly as before.

Found 2026-12-13 by ranking the Stop surfaces by the seconds the router logged: `repeated_reply` hit its 6 s budget
in 20 of 89 runs, and the cause was `_he_spoke_before_last_reply`, which parsed the whole 1.5 GB transcript from its
first line (9.61 s) while its sibling `_recent_assistant_texts` read from the end (0.02 s). The house already had a
guard against this fault (`test_stop_checks_read_the_end.py`), written after the 2026-09-24 incident, and it passed
because its fixture's replies are under 25 words, so the short-retry path never ran. This file reaches that path.

Two kinds of test, on purpose (Aria, 2026-12-13): the guard proves the new reader leaves the first line unread, and an
EQUIVALENCE test proves the new reader gives the old answer on every shape, with the old forward scan kept here as the
oracle. A speed fix that changed the answer would hide a behaviour change inside it. The unit itself (each assistant
text record counts as a "reply", so a reply split by a tool call is two) is kept exactly; changing it is a separate
change with its own test.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import hook_surfaces as hs
from divineos.core.reflection_room import _his_message

SENTINEL = "SENTINEL-FIRST-LINE-OF-THE-WHOLE-TRANSCRIPT"

LONG_A = (
    "The first reply says that the gate refused the earlier version, that the repair is to add the missing room, "
    "and that nothing else about the work has changed since he last read it in full."
)
LONG_B = (
    "The second reply says that the gate refused the earlier version, that the repair is to add the missing room, "
    "and that nothing else about the work has changed since he last read it in full."
)


def _user(text: str) -> str:
    return json.dumps({"type": "user", "message": {"role": "user", "content": text}})


def _assistant(text: str) -> str:
    return json.dumps(
        {
            "type": "assistant",
            "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
        }
    )


def _assistant_string(text: str) -> str:
    return json.dumps({"type": "assistant", "message": {"role": "assistant", "content": text}})


def _tool_only() -> str:
    return json.dumps(
        {
            "type": "assistant",
            "message": {
                "role": "assistant",
                "content": [{"type": "tool_use", "name": "Bash", "input": {"command": "ls"}}],
            },
        }
    )


def _tool_result() -> str:
    return json.dumps(
        {
            "type": "user",
            "message": {
                "role": "user",
                "content": [{"type": "tool_result", "content": "ok", "tool_use_id": "t1"}],
            },
        }
    )


def _notification() -> str:
    return _user(
        "<task-notification><summary>a background job finished</summary></task-notification>"
    )


def _transcript(tmp_path, tail: list[str], old_records: int = 0) -> dict:
    """A sentinel first line, ``old_records`` of padding history, then ``tail``. Returns a Stop payload."""
    path = tmp_path / "session.jsonl"
    pad = "x" * 150
    with path.open("w", encoding="utf-8") as fh:
        fh.write(_assistant(SENTINEL) + "\n")
        for i in range(old_records):
            fh.write(_user(f"old question {i} {pad}") + "\n")
            fh.write(_assistant(f"old answer {i} {pad}") + "\n")
        for line in tail:
            fh.write(line + "\n")
    return {"transcript_path": str(path)}


def _old_he_spoke_before_last_reply(payload: dict):
    """The function as it was before the change: a forward scan of the whole file. Kept here as the oracle."""
    from pathlib import Path

    raw = payload.get("transcript_path") or payload.get("transcript") or ""
    path = Path(raw) if raw else None
    if path is None or not path.is_file():
        return None
    spoke, replies = False, []
    with path.open(encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if _his_message(rec) is not None:
                spoke = True
                continue
            msg = rec.get("message") or {}
            if not isinstance(msg, dict) or msg.get("role") != "assistant":
                continue
            content = msg.get("content", [])
            has_text = (
                any(
                    isinstance(c, dict) and c.get("type") == "text" and c.get("text")
                    for c in content
                )
                if isinstance(content, list)
                else bool(isinstance(content, str) and content.strip())
            )
            if has_text:
                replies.append(spoke)
                spoke = False
    return replies[-1] if len(replies) >= 2 else None


def test_the_fixture_user_lines_really_are_his():
    """Control: the equivalence shapes below only mean something if a plain user line is read as a message of his."""
    assert _his_message(json.loads(_user("a question of his"))) is not None
    assert _his_message(json.loads(_tool_result())) is None
    assert _his_message(json.loads(_notification())) is None


@pytest.fixture
def count_sentinel_parses(monkeypatch):
    real = json.loads
    hits = {"n": 0}

    def counting(s, *args, **kwargs):
        if isinstance(s, (str, bytes)) and SENTINEL in (s if isinstance(s, str) else s.decode()):
            hits["n"] += 1
        return real(s, *args, **kwargs)

    monkeypatch.setattr(json, "loads", counting)
    return hits


def test_the_short_retry_path_leaves_the_first_line_unread(tmp_path, count_sentinel_parses):
    """The guard the house lacked: two replies of 25 or more words, at most three paragraphs, so the surface
    really takes the short-retry path, over a big file with the sentinel on its first line."""
    payload = _transcript(
        tmp_path,
        [
            _user("an earlier question of his"),
            _assistant(LONG_A),
            _user("a later message of his"),
            _assistant(LONG_B),
        ],
        old_records=9000,
    )
    outcome = hs.repeated_reply_surface(payload)
    assert outcome is not None and outcome.name == "repeated_reply"
    assert count_sentinel_parses["n"] == 0, (
        f"{count_sentinel_parses['n']} parse(s) of the transcript's first line on the short-retry path: "
        "the check read the whole file to find something near its end"
    )


def test_the_guard_can_see_the_slow_function_when_it_is_called_directly(
    tmp_path, count_sentinel_parses
):
    """Control for the guard: the OLD forward scan does parse the first line, so a guard that counts parses can fail."""
    payload = _transcript(
        tmp_path, [_assistant(LONG_A), _user("x"), _assistant(LONG_B)], old_records=50
    )
    _old_he_spoke_before_last_reply(payload)
    assert count_sentinel_parses["n"] >= 1


def _shapes() -> dict[str, list[str]]:
    return {
        "fewer than two replies": [_user("q"), _assistant(LONG_A)],
        "he spoke between the last two": [
            _user("q1"),
            _assistant(LONG_A),
            _user("q2"),
            _assistant(LONG_B),
        ],
        "nothing of his between (a retry)": [_user("q1"), _assistant(LONG_A), _assistant(LONG_B)],
        "a reply split by a tool call, he spoke before it": [
            _user("q1"),
            _assistant(LONG_A),
            _user("q2"),
            _assistant("the opening of the second reply"),
            _tool_only(),
            _tool_result(),
            _assistant("the rest of the second reply"),
        ],
        "a notification between the two": [_assistant(LONG_A), _notification(), _assistant(LONG_B)],
        "a tool result between the two": [
            _assistant(LONG_A),
            _tool_only(),
            _tool_result(),
            _assistant(LONG_B),
        ],
        "tool-only records are not replies": [_assistant(LONG_A), _tool_only(), _tool_only()],
        "a whitespace-only list block counts as text": [
            _user("q1"),
            _assistant(LONG_A),
            _user("q2"),
            _assistant("   "),
        ],
        "a whitespace-only string record does not count": [
            _user("q1"),
            _assistant(LONG_A),
            _user("q2"),
            _assistant_string("   "),
        ],
        "a string-content reply counts": [
            _user("q1"),
            _assistant_string(LONG_A),
            _assistant_string(LONG_B),
        ],
        "a message of his after the last reply is ignored": [
            _assistant(LONG_A),
            _assistant(LONG_B),
            _user("he spoke after both"),
        ],
        "his message sits well before the two": [
            _user("q0"),
            _assistant(LONG_A),
            _assistant(LONG_B),
        ],
        "a blank line and a line that is not JSON": [
            _assistant(LONG_A),
            "",
            "not json at all",
            _assistant(LONG_B),
        ],
    }


@pytest.mark.parametrize("name", sorted(_shapes()))
@pytest.mark.parametrize("old_records", [0, 3, 60])
def test_the_new_reader_answers_exactly_what_the_old_scan_answered(
    tmp_path, monkeypatch, name, old_records
):
    """With the windows forced small so they really widen, on every shape: the same answer as the whole-file scan."""
    monkeypatch.setattr(hs, "_STOP_TAIL_START", 300)
    payload = _transcript(tmp_path, _shapes()[name], old_records=old_records)
    assert hs._he_spoke_before_last_reply(payload) == _old_he_spoke_before_last_reply(payload), name


def test_two_far_apart_records_force_the_window_to_widen_and_still_agree(tmp_path, monkeypatch):
    """A long stretch of tool noise between the last two replies, bigger than the first window."""
    monkeypatch.setattr(hs, "_STOP_TAIL_START", 300)
    noise = [_tool_only() if i % 2 == 0 else _tool_result() for i in range(80)]
    for between_him in (False, True):
        mid = noise + ([_user("he spoke in the middle")] if between_him else [])
        payload = _transcript(
            tmp_path, [_assistant(LONG_A)] + mid + [_assistant(LONG_B)], old_records=5
        )
        assert hs._he_spoke_before_last_reply(payload) == _old_he_spoke_before_last_reply(payload)
        assert hs._he_spoke_before_last_reply(payload) is between_him


def test_a_missing_transcript_is_none_as_before(tmp_path):
    assert hs._he_spoke_before_last_reply({"transcript_path": str(tmp_path / "nope.jsonl")}) is None
    assert hs._he_spoke_before_last_reply({}) is None
