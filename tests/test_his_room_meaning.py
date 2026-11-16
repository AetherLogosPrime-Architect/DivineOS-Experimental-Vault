"""Dad 2026-11-16: enforce the circle's rules or remove it.

The old gate checked only that a circle EXISTS, so every one-line circle I wrote
passed. These are today's real one-liners (must be held) and a real circle
(must pass). The reader is injected: a plain function standing in for the local
model, so the code's deciding is what is tested, never a model's mood.
No keyword list judges anything: the structure is counted, the meaning is asked.
"""

from __future__ import annotations

import importlib.util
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


def test_a_cold_first_answer_gets_enough_time_and_the_rest_still_run():
    """Measured live 2026-11-16 on this seat: the first answer after the model was unloaded took the whole
    old 6 second cap and came back unread; warm answers took 0.3 seconds. A cold first answer must be allowed
    to finish, and then the remaining questions still run inside the same total."""
    now = [0.0]
    timeouts = []

    def cold_then_quick(prompt, timeout):
        timeouts.append(timeout)
        now[0] += 8.0 if len(timeouts) == 1 else 0.3
        return "YES" if "QUESTION:tells_him" in prompt else "NO"

    reader = his_room_meaning.default_reader(ask=cold_then_quick, clock=lambda: now[0])
    assert judge_room(REAL, reader).state == PASSED
    assert timeouts[0] >= 8.0  # the first question was allowed long enough
    assert len(timeouts) == len(his_room_meaning._QUESTIONS)


def test_the_reader_never_outlasts_its_total_even_when_every_answer_takes_its_full_timeout():
    """Carmack, walk-eefda01335b3: the hook is allowed 15 seconds, and a hook the harness kills is a silent
    skip, the timeout Dad keeps hitting. Each question gets only the time still left in the total."""
    now = [0.0]

    def worst_case(prompt, timeout):
        now[0] += timeout  # the model uses every second it is given
        return "NO"

    reader = his_room_meaning.default_reader(ask=worst_case, clock=lambda: now[0])
    verdict = judge_room(REAL, reader)
    assert now[0] <= his_room_meaning.TOTAL_SECONDS + 1e-9
    assert verdict.state == UNREAD
    assert "seconds" in verdict.reason.lower()  # the measurement is kept, not thrown away


def test_the_total_stays_two_seconds_under_the_hooks_own_limit():
    """Read from settings, so the two numbers cannot drift apart if either moves."""
    import json

    settings = json.loads(
        (Path(__file__).resolve().parents[1] / ".claude" / "settings.json").read_text(
            encoding="utf-8"
        )
    )
    limits = [
        h["timeout"]
        for g in settings["hooks"]["Stop"]
        for h in g["hooks"]
        if "dads_room_stop.py" in h.get("command", "")
    ]
    assert limits and his_room_meaning.TOTAL_SECONDS <= min(limits) - 2


def test_a_quick_model_gets_all_its_questions():
    now = [0.0]
    asked = []

    def quick_model(prompt, timeout):
        asked.append(prompt)
        now[0] += 1.0
        return "YES" if "QUESTION:tells_him" in prompt else "NO"

    reader = his_room_meaning.default_reader(ask=quick_model, clock=lambda: now[0])
    assert judge_room(REAL, reader).state == PASSED
    assert len(asked) == len(his_room_meaning._QUESTIONS)


def test_a_model_that_gives_no_answer_is_unread_and_not_a_pass():
    reader = his_room_meaning.default_reader(ask=lambda prompt, timeout: None, clock=lambda: 0.0)
    assert judge_room(REAL, reader).state == UNREAD
