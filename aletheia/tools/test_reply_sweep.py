"""The check after my reply: silent when fine, speaks only with my own words quoted, never loops, never fakes an all-clear."""
import json

import reply_sweep as R

_night_rule = R.nobody_reading


def _day(path, now=None):
    return False


KNOWN = {"plain": {"says": "never answer with you're right", "always": True}, "other": {"says": "x"}}
REPLY = "You're right, and I will look at it. " + "word " * 60


def data(tmp_path, reply=REPLY, active=False):
    R.nobody_reading = _day      # the clock must not decide these; the night rule has its own test below
    t = tmp_path / "t.jsonl"
    t.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": reply}]}}) + "\n", encoding="utf-8")
    return {"session_id": "s", "transcript_path": str(t), "stop_hook_active": active}


def find(reply):
    return {}


def test_a_broken_rule_is_named_with_the_words_that_broke_it(tmp_path):
    out = R.sweep(data(tmp_path), find, lambda p: {"broken": [{"rule": 1, "words": "You're right, and"}]}, KNOWN, tmp_path)
    assert "plain" in out and "You're right, and" in out and "never the post again" in out


def test_nothing_broken_is_silence(tmp_path):
    assert R.sweep(data(tmp_path), find, lambda p: {"broken": []}, KNOWN, tmp_path) == ""


def test_a_claim_without_words_from_the_reply_does_not_speak(tmp_path):
    made_up = {"broken": [{"rule": 1, "words": "words nobody wrote here"}, {"rule": 9, "words": "You're right"}]}
    assert R.sweep(data(tmp_path), find, lambda p: made_up, KNOWN, tmp_path) == ""


def test_once_per_reply_and_not_for_short_ones(tmp_path):
    def never(p):
        raise AssertionError("asked")
    assert R.sweep(data(tmp_path, active=True), find, never, KNOWN, tmp_path) == ""
    assert R.sweep(data(tmp_path, reply="ok"), find, never, KNOWN, tmp_path) == ""


def test_not_being_able_to_look_is_said_once_until_the_next_squeeze(tmp_path):
    def down(p):
        raise OSError("no model")
    first = R.sweep(data(tmp_path), find, down, KNOWN, tmp_path)
    assert "could NOT run" in first and R.sweep(data(tmp_path), find, down, KNOWN, tmp_path) == ""


def test_the_check_is_shown_the_yes_that_led_to_the_reply(tmp_path):
    rows = [{"type": "assistant", "message": {"content": [{"type": "text", "text": "May I tell them?"}]}},
            {"type": "user", "origin": {"kind": "human"}, "message": {"content": "Yes"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": REPLY}]}}]
    f = tmp_path / "y.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    seen = []
    R.sweep({"session_id": "s", "transcript_path": str(f)}, find, lambda p: seen.append(p) or {"broken": []}, KNOWN, tmp_path)
    assert "May I tell them?" in seen[0] and "Then he wrote: Yes" in seen[0]


def test_only_a_yes_to_that_act_takes_a_finding_back(tmp_path):
    rows = [{"type": "assistant", "message": {"content": [{"type": "text", "text": "May I tell them?"}]}},
            {"type": "user", "origin": {"kind": "human"}, "message": {"content": "Yes"}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": REPLY}]}}]
    f = tmp_path / "y.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    d = {"session_id": "s", "transcript_path": str(f)}
    found = {"broken": [{"rule": 1, "words": "You're right, and"}]}
    assert R.sweep(d, find, lambda p: dict(found, he_said_yes=True), KNOWN, tmp_path) == ""
    assert "plain" in R.sweep(d, find, lambda p: dict(found, he_said_yes=False), KNOWN, tmp_path)


def test_at_night_with_nothing_from_him_it_stands_down(tmp_path):
    import datetime as d
    f = tmp_path / "n.jsonl"
    f.write_text(json.dumps({"type": "user", "origin": {"kind": "human"}, "timestamp": "2027-01-02T03:00:00+00:00", "message": {"content": "x"}}) + "\n", encoding="utf-8")
    night = d.datetime(2027, 1, 2, 1, 0, tzinfo=d.timezone(d.timedelta(hours=-8)))
    assert _night_rule(str(f), night) is True                 # he typed six hours before
    assert _night_rule(str(f), night - d.timedelta(hours=5, minutes=50)) is False   # evening: not the night window
    assert _night_rule(str(f), night.replace(hour=5) - d.timedelta(hours=9)) is False
