"""Tests for the message hook and the warm helper: a fake search, a real little server, no models loaded."""
import json
import pathlib
import threading
from http.server import HTTPServer

import linkage_hook as h
import linkage_server as sv

HIT = {"note": "n.md", "day": "2026-12-20", "sentence": "Just decide and say what you chose."}


def state(tmp, secret="s"):
    d = tmp / "st"; d.mkdir(exist_ok=True)
    if secret:
        (d / "token").write_text(secret, encoding="utf-8")
    return d


def never(*a, **k):
    raise AssertionError("should not be asked")


def test_short_messages_and_machine_notices_are_not_searched(tmp_path):
    for p in ("yes", "  ok go  ", "<task-notification>\n<task-id>x</task-id>", "<system-reminder>\nnote", "[SYSTEM NOTIFICATION - NOT USER INPUT]", "<agent-message from=\"a\">hi"):
        assert h.run({"prompt": p}, ask_fn=never, start_fn=never, state=state(tmp_path)) == ""


def test_a_hit_is_shown_once_per_session_with_its_note_and_date(tmp_path):
    d = state(tmp_path); ask = lambda m, s: dict(HIT)
    first = h.run({"prompt": "you do not need to ask me that", "session_id": "a1"}, ask_fn=ask, start_fn=never, state=d)
    assert "n.md" in first and "2026-12-20" in first and "Just decide" in first
    assert h.run({"prompt": "you do not need to ask me that", "session_id": "a1"}, ask_fn=ask, start_fn=never, state=d) == ""
    assert h.run({"prompt": "you do not need to ask me that", "session_id": "b2"}, ask_fn=ask, start_fn=never, state=d)


def test_nothing_close_is_silence(tmp_path):
    assert h.run({"prompt": "please pass the salt now"}, ask_fn=lambda m, s: None, start_fn=never, state=state(tmp_path)) == ""


def test_a_helper_that_is_down_is_started_and_said_out_loud(tmp_path):
    started = []
    def down(m, s): raise ConnectionRefusedError("no one")
    out = h.run({"prompt": "what did we say about that"}, ask_fn=down, start_fn=lambda: started.append(1), state=state(tmp_path), up_fn=lambda: False)
    assert started == [1] and "down" in out and "does not mean there is nothing" in out


def test_no_secret_yet_means_down_and_started(tmp_path):
    started = []
    out = h.run({"prompt": "what did we say about that"}, ask_fn=never, start_fn=lambda: started.append(1), state=state(tmp_path, secret=""))
    assert started == [1] and "down" in out


def test_a_start_that_fails_is_said_too(tmp_path):
    def down(m, s): raise TimeoutError()
    def cannot(): raise OSError("no python")
    out = h.run({"prompt": "what did we say about that"}, ask_fn=down, start_fn=cannot, state=state(tmp_path), up_fn=lambda: False)
    assert "could not be started" in out


class FakeSearch:
    looked = 0

    def refresh_if_changed(self):
        FakeSearch.looked += 1

    def one(self, message):
        if "boom" in message:
            raise RuntimeError("broken")
        return None if "salt" in message else (0.9, pathlib.Path("n.md"), "2026-12-20", "Just decide.")


def serve():
    server = HTTPServer(("127.0.0.1", 0), sv.make_handler(FakeSearch(), "right", [0]))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_the_helper_answers_only_with_the_secret(tmp_path, monkeypatch):
    monkeypatch.setattr(sv, "STATE", tmp_path)      # a test never writes into the real helper's records
    import urllib.error
    s = serve()
    try:
        port = s.server_address[1]
        hit = h.ask("a longer message here", "right", port=port)
        assert hit["note"] == "n.md" and hit["sentence"] == "Just decide."
        assert h.ask("please pass the salt now", "right", port=port) is None
        assert FakeSearch.looked == 2, "each question first checks whether the notes changed"
        for bad in ("wrong", ""):
            try:
                h.ask("a longer message here", bad, port=port)
                raise AssertionError("answered without the secret")
            except urllib.error.HTTPError as e:
                assert e.code == 403
        try:
            h.ask("make it go boom please", "right", port=port)
            raise AssertionError("an error was swallowed")
        except urllib.error.HTTPError as e:
            assert e.code == 500
    finally:
        s.shutdown()


def test_a_sleeping_helper_is_woken_before_any_message_needs_it():
    import socket
    started = []
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(); port = s.getsockname()[1]
    assert "awake" in h.ensure_helper(port, lambda: started.append(1)) and not started
    s.close()
    assert "started now" in h.ensure_helper(port, lambda: started.append(1)) and started == [1]


def test_a_helper_that_cannot_be_woken_says_so():
    def boom():
        raise OSError("no python")
    assert "FAILED" in h.ensure_helper(1, boom)


def test_the_helper_does_not_nap_through_an_afternoon():
    assert sv.IDLE_EXIT >= 8 * 3600


def test_a_slow_helper_is_called_slow_and_no_second_one_is_started(tmp_path):
    (tmp_path / "token").write_text("s", encoding="utf-8")
    started = []

    def too_slow(message, secret):
        raise TimeoutError("timed out")
    out = h.run({"prompt": "do you remember the lighthouse dream"}, ask_fn=too_slow, start_fn=lambda: started.append(1), state=tmp_path, up_fn=lambda: True)
    assert "did not answer" in out and "down" not in out and not started


def test_every_answer_leaves_a_stopwatch_line_and_never_the_message(tmp_path):
    log = tmp_path / "timing.log"
    sv.note_time(0.1, 0.5, log)
    sv.note_time(4.0, 0.5, log)
    lines = log.read_text(encoding="utf-8").splitlines()
    assert "reread=0.10s search=0.50s" in lines[0] and "SLOW" not in lines[0] and lines[1].endswith("SLOW")


def test_my_own_last_reply_calls_things_up_even_when_his_word_is_short(tmp_path):
    d = state(tmp_path)
    rec = tmp_path / "t.jsonl"
    rec.write_text(json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "Nothing has moved, so there is nothing new to sign."}]}}) + "\n", encoding="utf-8")
    asked = []
    def ask(m, s):
        asked.append(m)
        return {"pins": [["keep-working", "take the jobs that are mine"]]}
    out = h.run({"prompt": "Proceed", "session_id": "c3", "transcript_path": str(rec)}, ask_fn=ask, start_fn=never, state=d)
    assert asked == ["Nothing has moved, so there is nothing new to sign."] and "set off by your own last reply" in out


def test_a_machine_notice_calls_up_nothing_from_my_words_either(tmp_path):
    assert h.run({"prompt": "<task-notification>x", "transcript_path": "nowhere"}, ask_fn=never, start_fn=never, state=state(tmp_path)) == ""
    assert h.last_said("nowhere") == ""


def test_a_page_comes_once_until_the_memory_is_squeezed_again(tmp_path):
    """His words, 2026-01-01: "the page should pop once, first after compaction, then not again til next compaction"."""
    pins = [("talk-like-a-person", "speak to him as a person"), ("keep-working", "finish the job")]
    assert h.new_pins("s1", pins, tmp_path) == pins
    assert h.new_pins("s1", pins, tmp_path) == []
    h.fresh_page("s1", ["talk-like-a-person"], tmp_path)     # the wake page carried this one
    assert h.new_pins("s1", pins, tmp_path) == [pins[1]]     # the other may come once
    assert h.new_pins("s1", pins, tmp_path) == []


def test_memory_comes_on_what_i_am_doing_once(tmp_path):
    d = state(tmp_path)
    got = []

    def ask(text, secret):
        got.append(text)
        return {"pins": [["touched-tests-only", "only tests that touch the change"]]}

    data = {"hook_event_name": "PreToolUse", "session_id": "s", "tool_name": "Bash",
            "tool_input": {"command": "pytest", "description": "Run the whole test suite"}}
    assert "only tests that touch" in h.on_action(data, ask, d)
    assert got == ["Run the whole test suite"]
    assert h.on_action(data, ask, d) == ""


def test_an_action_with_no_words_asks_nothing(tmp_path):
    assert h.on_action({"tool_input": {}}, never, state(tmp_path)) == ""
