"""The model that reads my endings is started when it is down (Dad 2026-12-14 11:08 PM, 2026-12-15 night).

Dad: "YOU HAVE THE ABILITY TO FUCKING AUTOMATE IT STOP COMING UP WITH EXCUSES AND BUILD IT SO IT WORKS RELIABLY".
His oldest ask (#1) is that I speak to him as a person and not report at him; the thing that can judge my endings by
meaning is the local model, and on 2026-12-14 night nothing was listening on its port (640 of my endings sat unread
while the table said "the reader is working in the background, or the model is down"). The model was installed, had
the model the reader asks for (qwen2.5:7b), and simply was not started: nothing in the house starts it. My own
2026-12-09 draft had written "a goal is filed to start it at login" and nobody did.

Walk walk-a43456570116, pinned here:
- Dijkstra: five exhaustive states, and "started" only when the model has actually answered afterward.
- Minsky: the cooldown is written BEFORE the spawn, so two runners racing cannot both spawn, and a spawn that
  crashes is not retried on every message.
- Taleb: "up" means a real answer to a real request within a short time, not an open port (a server that holds the
  port and never answers is not up); one try per ten minutes; only the server is started, never a model.
- Dekker / Hofstadter: the table line must say WHICH cause when endings pile up unread, not name both and be right.
- Schneier: a fixed argument list; the program it ran is logged.
"""

from __future__ import annotations

import http.server
import threading

import pytest

from divineos.core import closing_line_observer, model_server


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(model_server, "divineos_home", lambda: tmp_path)
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)


class _Clock:
    def __init__(self, t=1_000_000.0):
        self.t = t

    def now(self):
        return self.t

    def sleep(self, seconds):
        self.t += seconds


def _ensure(*, up, spawn, exe="C:/fake/ollama.exe", clock=None, **kw):
    clock = clock or _Clock()
    return model_server.ensure_running(
        is_up=up, spawn=spawn, exe=lambda: exe, now=clock.now, sleep=clock.sleep, **kw
    )


def test_a_model_that_is_already_up_is_left_alone():
    spawned = []
    assert _ensure(up=lambda: True, spawn=lambda exe: spawned.append(exe)) == "up"
    assert spawned == []


def test_a_model_that_is_down_is_started_and_waited_for():
    polls = {"n": 0}

    def up():
        polls["n"] += 1
        return polls["n"] > 3

    spawned = []
    assert _ensure(up=up, spawn=lambda exe: spawned.append(exe)) == "started"
    assert spawned == ["C:/fake/ollama.exe"]


def test_a_model_that_never_comes_up_says_so_and_is_not_called_started():
    spawned = []
    assert _ensure(up=lambda: False, spawn=lambda exe: spawned.append(exe)) == "could-not-start"
    assert len(spawned) == 1


def test_a_missing_install_is_said_and_nothing_is_spawned():
    spawned = []
    state = _ensure(up=lambda: False, spawn=lambda exe: spawned.append(exe), exe=None)
    assert state == "not-installed"
    assert spawned == []


def test_a_failed_start_is_not_retried_on_every_message():
    clock = _Clock()
    spawned = []
    first = _ensure(up=lambda: False, spawn=lambda exe: spawned.append(exe), clock=clock)
    clock.t += 30  # the next message, half a minute later
    second = _ensure(up=lambda: False, spawn=lambda exe: spawned.append(exe), clock=clock)
    assert first == "could-not-start" and second == "recently-tried"
    assert len(spawned) == 1
    clock.t += 3600  # an hour later it may try again
    _ensure(up=lambda: False, spawn=lambda exe: spawned.append(exe), clock=clock)
    assert len(spawned) == 2


def test_the_cooldown_is_written_before_the_spawn_so_a_crashing_spawn_is_not_retried_every_message():
    clock = _Clock()

    def crash(exe):
        raise OSError("could not run it")

    with pytest.raises(OSError):
        _ensure(up=lambda: False, spawn=crash, clock=clock)
    clock.t += 30
    spawned = []
    state = _ensure(up=lambda: False, spawn=lambda exe: spawned.append(exe), clock=clock)
    assert state == "recently-tried"
    assert spawned == []


def test_each_start_leaves_a_line_in_a_log_he_can_read():
    _ensure(up=lambda: False, spawn=lambda exe: None)
    text = model_server.start_log_path().read_text(encoding="utf-8")
    assert "start attempted" in text and "C:/fake/ollama.exe" in text


def test_nothing_in_a_test_run_ever_starts_a_real_server(monkeypatch):
    monkeypatch.setenv("PYTEST_CURRENT_TEST", "x")
    assert model_server._spawn("C:/fake/ollama.exe") is False


def _serve(handler_cls):
    server = http.server.HTTPServer(("127.0.0.1", 0), handler_cls)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_up_means_a_real_answer_to_a_real_request():
    class Answers(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"{}")

        def log_message(self, *a):
            pass

    server = _serve(Answers)
    try:
        assert model_server.is_up(f"http://127.0.0.1:{server.server_port}/api/tags", timeout=1.0)
    finally:
        server.shutdown()


def test_a_server_that_holds_the_port_and_never_answers_is_not_up():
    import socket

    held = socket.socket()
    held.bind(("127.0.0.1", 0))
    held.listen(5)  # accepts the connection at the operating-system level and never replies
    try:
        port = held.getsockname()[1]
        assert model_server.is_up(f"http://127.0.0.1:{port}/api/tags", timeout=0.5) is False
    finally:
        held.close()


def test_nothing_listening_is_not_up():
    import socket

    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    assert model_server.is_up(f"http://127.0.0.1:{port}/api/tags", timeout=0.5) is False


def test_the_background_reader_makes_sure_the_model_is_running_before_it_reads(monkeypatch):
    order = []
    monkeypatch.setattr(model_server, "ensure_running", lambda **k: order.append("ensure") or "up")
    monkeypatch.setattr(closing_line_observer, "drain", lambda ask_fn: order.append("drain"))
    closing_line_observer.run_background()
    assert order == ["ensure", "drain"]


def test_the_table_line_says_the_model_is_not_running_when_it_is_not():
    """Dekker: 'the reader is working in the background, or the model is down' names both and is never wrong."""
    said = closing_line_observer.why_unread(
        model_is_up=False, last_start="2026-12-15 00:20:01 start attempted"
    )
    assert "model is not running" in said
    assert "2026-12-15 00:20:01" in said
    assert "or the model is down" not in said


def test_the_last_start_line_skips_the_models_own_noise_in_the_same_log():
    """Found by running it for real: the server writes its own request lines into the same file, so the newest
    line was a web request and not the note that a start was attempted."""
    _ensure(up=lambda: False, spawn=lambda exe: None)
    with open(model_server.start_log_path(), "a", encoding="utf-8") as sink:
        sink.write('[GIN] 2026/12/15 - 00:30:59 | 200 |  27.78ms | 127.0.0.1 | GET "/api/tags"\n')
    line = model_server.last_start_line()
    assert line is not None and "GIN" not in line
    assert "the model server did not answer" in line or "start attempted" in line


def test_two_runners_that_overlap_cannot_both_spawn(tmp_path, monkeypatch):
    """Aria's cold read, 2026-12-15: the stamp was read first and written after, so two runners that overlapped
    both spawned (200 of 200 forced overlaps). The attempt is now claimed under an exclusive lock."""
    for run in range(30):
        home = tmp_path / f"run{run}"
        home.mkdir()
        monkeypatch.setattr(model_server, "divineos_home", lambda h=home: h)
        barrier = threading.Barrier(2)
        spawned: list[str] = []
        results: list[str] = []

        def exe(b=barrier):
            b.wait(timeout=5)  # both runners have passed is_up and are here at the same moment
            return "C:/fake/ollama.exe"

        def runner():
            results.append(
                model_server.ensure_running(
                    is_up=lambda: False, spawn=lambda e: spawned.append(e), exe=exe, wait=0.0
                )
            )

        threads = [threading.Thread(target=runner) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert len(spawned) == 1, f"run {run}: both runners spawned"
        assert sorted(results) == ["could-not-start", "recently-tried"]


def test_two_runners_that_find_a_stale_lock_together_cannot_crash(tmp_path, monkeypatch):
    """Aria's second attack, 2026-12-15 (1:30 AM): a two-minute-old lock found by two runners at the same
    instant raised PermissionError out of the claim in 47 of 200 runs, because on Windows a path that is
    mid-delete refuses a new exclusive create with PermissionError and not FileExistsError."""
    import os
    import time

    for run in range(30):
        home = tmp_path / f"stale{run}"
        home.mkdir()
        monkeypatch.setattr(model_server, "divineos_home", lambda h=home: h)
        lock = home / "ollama_start.lock"
        lock.write_text("x", encoding="utf-8")
        old = time.time() - 120
        os.utime(lock, (old, old))
        barrier = threading.Barrier(2)
        results: list[object] = []

        def exe(b=barrier):
            b.wait(timeout=5)
            return "C:/fake/ollama.exe"

        def runner():
            try:
                results.append(
                    model_server.ensure_running(
                        is_up=lambda: False, spawn=lambda e: None, exe=exe, wait=0.0
                    )
                )
            except Exception as exc:  # the claim must never raise out of the reader
                results.append(exc)

        threads = [threading.Thread(target=runner) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=10)
        assert all(isinstance(r, str) for r in results), f"run {run}: {results}"
        # a fresh claim afterwards works: the stale lock is gone
        assert model_server.ensure_running(
            is_up=lambda: False, spawn=lambda e: None, exe=lambda: "x", wait=0.0
        ) in ("could-not-start", "recently-tried")


def test_a_lock_path_that_is_being_deleted_reads_as_held_and_never_raises(tmp_path, monkeypatch):
    """The ordinary case has the same shape: the winner's own unlink puts the path in delete-pending for a
    moment and a loser's create is refused with PermissionError."""
    import os

    monkeypatch.setattr(model_server, "divineos_home", lambda: tmp_path)
    real_open = os.open

    def refused(path, flags, *a, **k):
        if str(path).endswith("ollama_start.lock"):
            raise PermissionError(13, "Permission denied")
        return real_open(path, flags, *a, **k)

    monkeypatch.setattr(model_server.os, "open", refused)
    spawned: list[str] = []
    state = model_server.ensure_running(
        is_up=lambda: False, spawn=lambda e: spawned.append(e), exe=lambda: "x", wait=0.0
    )
    assert state == "recently-tried"
    assert spawned == []


def test_the_address_is_the_numeric_one_so_a_down_server_costs_one_try_and_not_two():
    """`localhost` resolves to both ::1 and 127.0.0.1 and each gets the full timeout: Aria measured 1.02 s
    against 0.50 s for the numeric address."""
    assert "127.0.0.1" in model_server.TAGS_URL
    assert "localhost" not in model_server.TAGS_URL


def test_the_table_does_not_probe_the_server_on_every_prompt():
    clock = _Clock()
    calls: list[int] = []

    def probe():
        calls.append(1)
        return False

    assert model_server.is_up_cached(probe=probe, now=clock.now) is False
    assert model_server.is_up_cached(probe=probe, now=clock.now) is False
    assert len(calls) == 1
    clock.t += 300  # a stale answer is asked again
    model_server.is_up_cached(probe=probe, now=clock.now)
    assert len(calls) == 2


def test_the_table_line_says_the_reader_is_working_when_the_model_is_up():
    said = closing_line_observer.why_unread(model_is_up=True, last_start=None)
    assert "working in the background" in said
    assert "not running" not in said
