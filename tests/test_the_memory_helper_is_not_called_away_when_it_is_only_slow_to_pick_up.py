"""The memory helper is not called away when it is only slow to pick up (Dad 2026-12-14 11:08 PM).

Dad: "YOU HAVE THE ABILITY TO FUCKING AUTOMATE IT STOP COMING UP WITH EXCUSES AND BUILD IT SO IT WORKS RELIABLY".

Measured that night from the hook log: the end-of-message memory check (own_words_link) was recorded `errored` 39
times in the day and answered 0 times before 7 PM; after 7 PM it errored 4 times in about 70. The helper was
listening when probed, yet the real call timed out at 0.31 s. Walk walk-f2e8f75980d3, pinned here:
- Einstein / Shannon: "timed out" is one symbol for two causes (nothing listening, which on Windows fails slowly and
  so also reads as a timeout; versus listening but slow). The cause is told apart and named.
- Meadows / Taleb: a helper that is only busy must NOT be called away and must NOT have a second helper started;
  one that is truly not running says so and is started.
- Maturana and Varela: the helper serves one question at a time; callers that arrive while it is busy must queue,
  not be dropped.
- Wittgenstein: no abstract "away"; the message says the concrete thing.
"""

from __future__ import annotations

import socket
import threading
import time

import pytest

from divineos.core import warm_desk

_KEY = b"k" * 32


def _serve(handler):
    desk = warm_desk.Desk(handler, ("127.0.0.1", 0), _KEY)
    threading.Thread(target=desk.serve_forever, daemon=True).start()
    return desk


@pytest.fixture
def awake_desk():
    desk = _serve(lambda text, session: ("found", "a lesson he taught"))
    try:
        yield desk
    finally:
        desk.close()


def test_an_awake_helper_answers(awake_desk):
    assert warm_desk.ask("words", "s", awake_desk.address, _KEY) == ("found", "a lesson he taught")


def test_a_connect_that_times_out_once_is_retried_and_still_answered(monkeypatch, awake_desk):
    real = socket.create_connection
    calls = {"n": 0}

    def flaky(address, timeout=None, *a, **k):
        calls["n"] += 1
        if calls["n"] == 1:
            raise TimeoutError("timed out")
        return real(address, timeout=timeout, *a, **k)

    monkeypatch.setattr(warm_desk.socket, "create_connection", flaky)
    state, _ = warm_desk.ask("words", "s", awake_desk.address, _KEY)
    assert state == "found", "one slow connect on a busy machine must not read as a dead helper"
    assert calls["n"] >= 2


def test_a_helper_that_is_not_running_says_nothing_is_listening_and_asks_to_be_started():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    address = sock.getsockname()
    sock.close()
    started = time.time()
    state, message = warm_desk.ask("words", "s", address, _KEY)
    assert state == "could-not-ask", "not running is the one case that starts a helper"
    assert "nothing is listening" in message
    assert time.time() - started < 7.0


def test_a_helper_too_busy_to_pick_up_is_not_called_away_and_is_not_started_again(
    monkeypatch, awake_desk
):
    def always_slow(address, timeout=None, *a, **k):
        raise TimeoutError("timed out")

    monkeypatch.setattr(warm_desk.socket, "create_connection", always_slow)
    state, message = warm_desk.ask("words", "s", awake_desk.address, _KEY)
    assert state == "could-not-look", "busy must not take the road that starts another helper"
    assert "too busy" in message and "twice" in message
    assert "away" not in message.lower()


def test_callers_that_arrive_while_the_helper_is_busy_queue_and_are_all_answered():
    def slow(text, session):
        time.sleep(0.3)
        return "found", f"answer for {text}"

    desk = _serve(slow)
    results: list = []

    def call(n: int) -> None:
        results.append(warm_desk.ask(f"q{n}", "s", desk.address, _KEY, timeout=6.0))

    threads = [threading.Thread(target=call, args=(n,)) for n in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=15)
    desk.close()
    assert len(results) == 4
    assert all(state == "found" for state, _ in results), results


def test_a_start_leaves_a_trace_so_a_start_that_fails_is_not_silent(monkeypatch, tmp_path):
    """Meadows: the start used to throw its output away, so a day of failed starts left nothing to read."""
    log = tmp_path / "warm_desk_start.log"
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setattr(warm_desk, "start_log_path", lambda: log)
    seen = {}

    class FakePopen:
        def __init__(self, argv, **kwargs):
            seen["argv"] = argv
            seen["stderr_is_the_log"] = getattr(kwargs.get("stderr"), "name", None) == str(log)

    monkeypatch.setattr(warm_desk.subprocess, "Popen", FakePopen)
    assert warm_desk.start_detached() is True
    text = log.read_text(encoding="utf-8")
    assert "start attempted" in text
    assert seen["argv"][0] in text, "the line names which Python was used"
    assert seen["stderr_is_the_log"], "the new helper's own errors land in the same file"


def test_the_stop_check_starts_a_helper_only_when_none_is_running(monkeypatch):
    from divineos.core import own_words_stop

    started = []
    monkeypatch.setattr(warm_desk, "start_detached", lambda: started.append(1) or True)
    monkeypatch.setattr(own_words_stop, "my_words", lambda text: "some words of mine")
    monkeypatch.setattr(
        "divineos.core.reflection_room.read_tail", lambda path: "tail", raising=False
    )
    data = {"transcript_path": "x", "session_id": "s"}

    monkeypatch.setattr(
        warm_desk, "ask_the_desk", lambda text, session: ("could-not-look", "too busy: twice")
    )
    own_words_stop.run_for_stop(data)
    assert started == [], "a busy helper must not have another started beside it"

    monkeypatch.setattr(
        warm_desk,
        "ask_the_desk",
        lambda text, session: ("could-not-ask", "nothing is listening"),
    )
    own_words_stop.run_for_stop(data)
    assert started == [1], "a helper that is not running is started"
