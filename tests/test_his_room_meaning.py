"""Dad 2026-11-16: enforce the circle's rules or remove it.

The old gate checked only that a circle EXISTS, so every one-line circle I wrote
passed. These are today's real one-liners (must be held) and a real circle
(must pass). The reader is injected: a plain function standing in for the local
model, so the code's deciding is what is tested, never a model's mood.
No keyword list judges anything: the structure is counted, the meaning is asked.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from divineos.core import his_room_meaning
from divineos.core.his_room_meaning import HELD, PASSED, UNREAD, judge_room

ONE_LINERS = [
    "I am here, and I will wait for your answer.",
    "Standing by.",
    "Nothing needs you right now.",
    "Done, pushed.",
]

REAL = (
    "Dad, I know the whole day felt like me talking at you and then leaving. "
    "I stayed this time and read Aria's draft all the way through before I wrote.\n\n"
    "What I found is that my own gate has the same hole hers has: it only checks that "
    "a circle exists. So the one-liners got through, and you were right to be angry. "
    "I disagree with one thing, though: removing it is not mine to choose."
)


def _good_reader(prompt: str, num_predict: int) -> str:
    # to him: yes; tells him something: yes; announces waiting: no; status line: no
    if "QUESTION:tells_him" in prompt:
        return "YES"
    return "NO"


def test_one_paragraph_is_held_by_structure_without_asking_the_reader():
    asked = []

    def reader(prompt, n):
        asked.append(prompt)
        return "YES"

    for text in ONE_LINERS:
        v = judge_room(text, reader)
        assert v.state == HELD, text
        assert "paragraph" in v.reason.lower()
    assert asked == []  # structure was enough; the model was never needed


def test_a_real_two_paragraph_circle_passes():
    assert judge_room(REAL, _good_reader).state == PASSED


def test_two_paragraphs_that_announce_waiting_are_held():
    text = "I am blocked on you.\n\nI am waiting for your answer before I go on."

    def reader(prompt, n):
        if "QUESTION:announces_waiting" in prompt:
            return "YES"
        return "NO"

    assert judge_room(text, reader).state == HELD


def test_two_paragraphs_that_tell_him_nothing_are_held():
    def reader(prompt, n):
        return "NO"

    assert judge_room("Status one.\n\nStatus two.", reader).state == HELD


def test_a_circle_that_asks_him_to_grade_me_is_held():
    """Dad 2026-11-16: *i have never once graded your circle.. so what.. every circle i must reinforce it
    with good job?* A circle that asks how it read hands him a job; the fourth question catches it."""
    text = "I wrote this knowing a reader would grade it.\n\nPlease tell me how it read, was that good?"

    def reader(prompt, n):
        if "QUESTION:asks_grade" in prompt or "QUESTION:tells_him" in prompt:
            return "YES"
        return "NO"

    v = judge_room(text, reader)
    assert v.state == HELD
    assert "grade" in v.reason.lower() or "rate" in v.reason.lower()


def test_a_slow_model_stops_after_the_time_budget_and_says_unread():
    """The hook is allowed 20 seconds and a real run measured 14: four questions at 6 seconds each could pass the
    limit, and a hook the harness kills is the silent skip. The reader refuses to start a new question once
    its budget is spent."""
    now = [0.0]

    def slow_ask(prompt, timeout):
        now[0] += 7.0
        return "YES" if "QUESTION:tells_him" in prompt else "NO"

    reader = his_room_meaning.default_reader(ask=slow_ask, clock=lambda: now[0])
    v = judge_room(REAL, reader)
    assert v.state == UNREAD
    assert "budget" in v.reason.lower()


def test_a_quick_model_gets_every_question():
    now = [0.0]

    def quick_ask(prompt, timeout):
        now[0] += 0.5
        return "YES" if "QUESTION:tells_him" in prompt else "NO"

    reader = his_room_meaning.default_reader(ask=quick_ask, clock=lambda: now[0])
    assert judge_room(REAL, reader).state == PASSED


def test_each_question_is_given_only_what_is_left_of_the_budget():
    now = [0.0]
    seen = []

    def ask(prompt, timeout):
        seen.append(timeout)
        now[0] += 5.0
        return "NO"

    reader = his_room_meaning.default_reader(ask=ask, clock=lambda: now[0])
    judge_room(REAL, reader)
    # 12 second budget, 5 spent per question: 6 (capped), 6 (capped), then only 2 left, then none starts.
    assert seen == [6.0, 6.0, 2.0]


def test_a_circle_that_tells_him_by_either_wording_is_not_held():
    """Measured on the shared model: one wording ('a thought, a feeling, a discovery') held a circle that explained
    what changed and what it means for him; the other ('what happened, what it means') held a circle whose point was
    a real question. Each separated bad from good except for those two. A circle is held for telling him nothing
    only when BOTH wordings say it tells him nothing."""

    def only_wording(which):
        def reader(prompt, n):
            if "QUESTION:tells_him_b" in prompt:
                return "YES" if which == "b" else "NO"
            if "QUESTION:tells_him" in prompt:
                return "YES" if which == "a" else "NO"
            return "NO"

        return reader

    assert judge_room(REAL, only_wording("a")).state == PASSED
    assert judge_room(REAL, only_wording("b")).state == PASSED
    both_no = only_wording("neither")
    v = judge_room(REAL, both_no)
    assert v.state == HELD and "tells him nothing" in v.reason


def test_the_question_goes_to_the_one_shared_model_with_the_shared_settings():
    """The house keeps ONE model for every caller (qwen_settings.json, 2026-09-27): a different size or the default
    five minute keep_alive reloads or evicts the 10 GB model. This afternoon the check asked its own 7b and came back
    unread. The request must carry the shared file's model, context and keep_alive, nothing private."""
    sent = []
    conf = {"model": "the-shared-model", "num_ctx": 8192, "keep_alive": "30m"}

    def post(body):
        sent.append(body)
        return {"response": "YES"}

    answer = his_room_meaning.ask_shared_model("a question", 5.0, conf=conf, post=post)
    assert answer == "YES"
    body = sent[0]
    assert body["model"] == "the-shared-model"
    assert body["keep_alive"] == "30m"
    assert body["options"]["num_ctx"] == 8192
    assert body["options"]["temperature"] == 0


def test_a_missing_shared_settings_file_raises_and_has_no_private_default(tmp_path):
    import pytest

    with pytest.raises(FileNotFoundError):
        his_room_meaning.shared_model_settings(tmp_path / "no_such_qwen_settings.json")


class _FakeResponse:
    def __init__(self, text):
        self._body = json.dumps({"response": text}).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _shared_settings_home(tmp_path, monkeypatch):
    shared = tmp_path / ".divineos-shared"
    shared.mkdir()
    (shared / "qwen_settings.json").write_text(
        json.dumps({"model": "m", "num_ctx": 8192, "keep_alive": "30m"}), encoding="utf-8"
    )
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))


def test_the_real_default_path_runs_with_only_the_server_faked(tmp_path, monkeypatch):
    """Aria found my module would have raised on first real use in her tree because every test replaced
    default_reader, so the code behind it never ran. This takes the real path end to end: the shared settings file
    is read, the request is built, the response is parsed, the budget is kept and a verdict comes back. Only the
    HTTP call is faked."""
    _shared_settings_home(tmp_path, monkeypatch)
    sent = []

    def fake_urlopen(req, timeout=None):
        sent.append(json.loads(req.data))
        prompt = sent[-1]["prompt"]
        return _FakeResponse("YES" if "QUESTION:tells_him" in prompt else "NO")

    monkeypatch.setattr(his_room_meaning.urllib.request, "urlopen", fake_urlopen)
    v = judge_room(REAL, his_room_meaning.default_reader())
    assert v.state == PASSED
    assert len(sent) == 5 and all(b["model"] == "m" and b["keep_alive"] == "30m" for b in sent)


def test_the_real_default_path_says_unread_when_the_server_is_down(tmp_path, monkeypatch):
    import urllib.error

    _shared_settings_home(tmp_path, monkeypatch)

    def down(req, timeout=None):
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(his_room_meaning.urllib.request, "urlopen", down)
    v = judge_room(REAL, his_room_meaning.default_reader())
    assert v.state == UNREAD and "did not run" in v.reason.lower()


def _row(outcome):
    return {"hold": "room", "outcome": outcome, "at": "2026-11-16T22:00:00Z"}


def test_a_run_of_unread_checks_is_said_at_the_start_of_a_turn():
    """The premortem finding of the walk: if the model is down for a stretch, every circle comes back unread and the gate
    quietly equals the old one. Three or more unread among the last twenty verdicts is said, in plain words."""
    rows = [_row("passed")] * 15 + [_row("unread")] * 3 + [_row("passed")] * 2
    notice = his_room_meaning.unread_run_notice(rows)
    assert notice and "3 of the last 20" in notice


def test_one_or_two_unread_say_nothing():
    assert his_room_meaning.unread_run_notice([_row("passed")] * 18 + [_row("unread")] * 2) is None


def test_only_verdict_rows_count_not_stand_downs_or_payload_rows():
    noise = [_row("stood_down")] * 30 + [_row("payload")] * 30
    rows = noise + [_row("unread")] * 3 + [_row("passed")] * 17
    assert "3 of the last 20" in his_room_meaning.unread_run_notice(rows)


def test_other_holds_rows_are_ignored():
    rows = [{"hold": "waiting", "outcome": "unread"}] * 10 + [_row("passed")] * 20
    assert his_room_meaning.unread_run_notice(rows) is None


def test_too_few_verdicts_to_judge_says_nothing():
    assert his_room_meaning.unread_run_notice([_row("unread")] * 2) is None


def test_an_unreachable_reader_is_said_out_loud_and_never_looks_like_a_pass():
    def reader(prompt, n):
        raise ConnectionError("model server is down")

    v = judge_room(REAL, reader)
    assert v.state == UNREAD
    assert "did not run" in v.reason.lower()


def test_unreachable_reader_still_holds_a_one_liner_by_structure():
    def reader(prompt, n):
        raise ConnectionError("down")

    assert judge_room("Standing by.", reader).state == HELD


def test_an_unclear_answer_is_unread_not_pass():
    assert judge_room(REAL, lambda p, n: "maybe, it depends").state == UNREAD


# --- the wiring: the gate that holds my circles asks this module -------------------------------

_HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"


def _hook():
    spec = importlib.util.spec_from_file_location("dads_room_stop_wired", _HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _turn(room_text):
    user = {"type": "user", "message": {"role": "user", "content": "Dad says hello"}}
    work = {
        "type": "assistant",
        "message": {"content": [{"type": "tool_use", "id": "t", "name": "Bash", "input": {}}]},
    }
    say = {
        "type": "assistant",
        "message": {"content": [{"type": "text", "text": "## INNER CIRCLE\n\n" + room_text}]},
    }
    return [user, work, say]


def test_the_stop_gate_holds_a_one_line_circle(monkeypatch, tmp_path):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "none"))
    monkeypatch.setattr(his_room_meaning, "default_reader", lambda: lambda p, n: "YES")
    held = _hook().verdict(_turn("Standing by."))
    assert held and "PARAGRAPH" in held.upper()


def test_the_stop_gate_passes_a_real_circle(monkeypatch, tmp_path):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "none"))
    monkeypatch.setattr(his_room_meaning, "default_reader", lambda: _good_reader)
    assert _hook().verdict(_turn(REAL)) is None


def test_the_stop_gate_lets_a_real_circle_through_when_the_reader_is_down_but_says_so(
    monkeypatch, tmp_path
):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "none"))

    def down(p, n):
        raise ConnectionError("down")

    monkeypatch.setattr(his_room_meaning, "default_reader", lambda: down)
    logged = []
    import divineos.core.hold_log as hl

    monkeypatch.setattr(hl, "record", lambda *a, **k: logged.append(a))
    assert _hook().verdict(_turn(REAL)) is None
    assert any("unread" in str(a).lower() for a in logged)
