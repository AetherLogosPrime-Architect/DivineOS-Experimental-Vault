"""The warm desk (Dad 2026-12-02: "keep the librarian at her desk"; walk-1711b24f52d2).

One process holds the memory link's lanes warm and answers the end-of-turn search, so the hook stops paying the
cold read every turn. The invariant the walk named: the desk's answer is exactly the cold path's answer for the
same text, and a desk that cannot be asked says so in plain words, never as "nothing close"."""

import threading
import time
from types import SimpleNamespace

import pytest

from divineos.core import own_words_stop, warm_desk

TEXT = (
    "I am saying a long enough thing about the gate and the doorbell and the memory search so that it "
    "clears the length floor and the window carries real meaning to look up in the lanes today."
)


def _fake_retrieve(window, _unused):
    return [
        SimpleNamespace(
            source="knowledge",
            similarity=0.8,
            content="The doorbell must not starve the cheap guards.",
            path_or_ref="k1",
        )
    ]


def _cold(tmp_path, session):
    return own_words_stop.hand_back(
        TEXT,
        session,
        state_file=tmp_path / "cold_state.json",
        log_file=tmp_path / "cold_log.jsonl",
        retrieve=_fake_retrieve,
    )


@pytest.fixture
def desk(tmp_path):
    address = ("127.0.0.1", 0)
    key = b"test-key"

    def handler(text, session):
        return own_words_stop.hand_back(
            text,
            session,
            state_file=tmp_path / "desk_state.json",
            log_file=tmp_path / "desk_log.jsonl",
            retrieve=_fake_retrieve,
        )

    server = warm_desk.Desk(handler, address, key)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server, key
    server.close()
    thread.join(timeout=3)


def test_the_desk_answers_exactly_what_the_cold_path_answers(tmp_path, desk):
    server, key = desk
    cold = _cold(tmp_path, "s-cold")
    warm = warm_desk.ask(TEXT, "s-warm", server.address, key, timeout=3)
    assert cold[0] == "found" and warm[0] == "found"
    assert warm == cold


def test_a_second_ask_about_the_same_session_does_not_repeat_what_was_shown(tmp_path, desk):
    server, key = desk
    first = warm_desk.ask(TEXT, "s1", server.address, key, timeout=3)
    again = warm_desk.ask(TEXT, "s1", server.address, key, timeout=3)
    assert first[0] == "found"
    assert again[0] == "nothing"


def test_a_desk_that_is_away_says_so_and_never_reads_as_nothing_close():
    state, message = warm_desk.ask(TEXT, "s2", ("127.0.0.1", 9), b"k", timeout=1)
    assert state == "could-not-ask"
    assert "librarian is away" in message
    assert "not the same as finding nothing" in message


def test_asking_an_away_desk_is_fast(tmp_path):
    """Loosened from 1.5 s to 3.5 s on 2026-12-14 (walk-f2e8f75980d3). The old limit was met by giving up after a
    0.3 s probe, which also gave up on a desk that was only busy: 39 of 39 runs failed before 7 PM. A refused
    connect on Windows takes about two seconds to say refused, so telling 'nobody is listening' from 'slow' costs
    about that. It is paid once, by the message that finds the desk dead (a desk is started right then), and it
    fits the hook's six-second budget; being 'fast' by calling a busy desk dead was the defect."""
    started = time.perf_counter()
    warm_desk.ask(TEXT, "s3", ("127.0.0.1", 9), b"k", timeout=1)
    assert time.perf_counter() - started < 3.5


def test_a_wrong_key_is_refused_and_reads_as_away(desk):
    server, _ = desk
    state, message = warm_desk.ask(TEXT, "s4", server.address, b"another-key", timeout=2)
    assert state == "could-not-ask" and "librarian is away" in message


def test_a_handler_that_raises_is_said_aloud_and_the_desk_keeps_serving(tmp_path):
    calls = {"n": 0}

    def handler(text, session):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("lane read failed")
        return ("nothing", None)

    server = warm_desk.Desk(handler, ("127.0.0.1", 0), b"k2")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        bad = warm_desk.ask(TEXT, "s5", server.address, b"k2", timeout=3)
        good = warm_desk.ask(TEXT, "s5", server.address, b"k2", timeout=3)
    finally:
        server.close()
        thread.join(timeout=3)
    assert bad[0] == "could-not-ask" and "lane read failed" in bad[1]
    assert good == ("nothing", None)


def test_the_desk_rebuilds_its_lanes_when_they_are_older_than_the_limit():
    """Freshness: a note learned after the desk loaded must show up within a bounded time, and the bound is a
    named number, never 'whenever'."""
    assert warm_desk.LANES_MAX_AGE_SECONDS <= 600
    clock = {"t": 1000.0}
    rebuilds = []
    keeper = warm_desk.Freshness(lambda: rebuilds.append(1), clock=lambda: clock["t"])
    keeper.before_answer()
    keeper.before_answer()
    assert len(rebuilds) == 1
    clock["t"] += warm_desk.LANES_MAX_AGE_SECONDS + 1
    keeper.before_answer()
    assert len(rebuilds) == 2


def _stop_with(monkeypatch, tmp_path, asked, left, started):
    """Run the real run_for_stop with the desk's answer scripted and everything else pinned."""
    from divineos.core import ask_after_his_words, reflection_room

    monkeypatch.setattr(reflection_room, "read_tail", lambda path: [])
    monkeypatch.setattr(own_words_stop, "my_words", lambda records: TEXT)
    monkeypatch.setattr(ask_after_his_words, "check", lambda text: ("nothing", None))
    monkeypatch.setattr(warm_desk, "ask_the_desk", asked)
    monkeypatch.setattr(warm_desk, "start_detached", lambda: started.append(1))
    monkeypatch.setattr(
        own_words_stop, "leave_for_next_message", lambda session, part: left.append(part)
    )
    return own_words_stop.run_for_stop(
        {"transcript_path": str(tmp_path / "t.jsonl"), "session_id": "sx"}
    )


def test_the_stop_search_asks_the_desk_and_leaves_what_it_found(monkeypatch, tmp_path):
    left, started = [], []
    problems = _stop_with(
        monkeypatch, tmp_path, lambda text, session: ("found", "WHAT IT FOUND"), left, started
    )
    assert problems == [] and left == ["WHAT IT FOUND"] and started == []


def test_when_the_desk_is_away_the_stop_says_so_and_starts_her_without_loading_lanes(
    monkeypatch, tmp_path
):
    left, started = [], []

    def never_cold(*args, **kwargs):
        raise AssertionError("the hook must not cold-load the lanes itself")

    monkeypatch.setattr(own_words_stop, "hand_back", never_cold)
    problems = _stop_with(
        monkeypatch,
        tmp_path,
        lambda text, session: ("could-not-ask", warm_desk.AWAY.format(why="x")),
        left,
        started,
    )
    assert any("librarian is away" in p for p in problems)
    assert started == [1] and left == []


def test_starting_the_desk_never_happens_inside_a_test_run():
    assert warm_desk.start_detached() is False


def test_one_desk_per_home_and_the_address_comes_from_the_home(monkeypatch, tmp_path):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "a"))
    first = warm_desk.settings()
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "b"))
    second = warm_desk.settings()
    assert first[0][0] == "127.0.0.1" and 20000 <= first[0][1] < 40000
    assert first != second


def test_two_checkouts_of_the_code_never_share_one_desk_even_on_one_home(monkeypatch, tmp_path):
    """Aria's cold read, 2026-12-02: a trial copy with no marker file resolves to the default home, so a desk started
    from it would sit on the live desk's port and answer with the OLD code. The desk's address therefore also
    depends on where the code lives, so each checkout gets its own desk even when the data home is shared."""
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(warm_desk, "_code_root", lambda: tmp_path / "checkout-a")
    first = warm_desk.settings()
    monkeypatch.setattr(warm_desk, "_code_root", lambda: tmp_path / "checkout-b")
    second = warm_desk.settings()
    assert first != second


def test_the_same_checkout_and_home_always_give_the_same_desk(monkeypatch, tmp_path):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path / "home"))
    monkeypatch.setattr(warm_desk, "_code_root", lambda: tmp_path / "checkout-a")
    assert warm_desk.settings() == warm_desk.settings()


def test_a_desk_whose_code_changed_retires_after_answering_so_the_next_ask_starts_a_fresh_one():
    """A running desk holds the OLD code. Without this, an edit to the search would not reach me until someone
    restarted her by hand, and the fix would look broken. She answers the question in front of her, then leaves."""
    state = {"retire": False}

    def handler(text, session):
        state["retire"] = True
        return ("nothing", None)

    server = warm_desk.Desk(handler, ("127.0.0.1", 0), b"k3", retire_when=lambda: state["retire"])
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    first = warm_desk.ask(TEXT, "s6", server.address, b"k3", timeout=3)
    thread.join(timeout=3)
    assert first == ("nothing", None)
    assert not thread.is_alive()
    gone = warm_desk.ask(TEXT, "s6", server.address, b"k3", timeout=1)
    assert gone[0] == "could-not-ask"


def test_the_code_fingerprint_changes_when_a_file_the_desk_runs_changes(tmp_path):
    a = tmp_path / "a.py"
    a.write_text("x = 1\n", encoding="utf-8")
    before = warm_desk.code_fingerprint([a])
    assert warm_desk.code_fingerprint([a]) == before
    a.write_text("x = 22\n", encoding="utf-8")
    assert warm_desk.code_fingerprint([a]) != before
