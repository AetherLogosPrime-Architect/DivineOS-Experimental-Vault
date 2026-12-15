"""Starts the local language model server when it is down, so the reader that judges my endings has a judge.

Dad 2026-12-14 11:08 PM: "YOU HAVE THE ABILITY TO FUCKING AUTOMATE IT STOP COMING UP WITH EXCUSES AND BUILD IT SO IT
WORKS RELIABLY". His oldest ask (#1) is that I speak to him as a person and not report at him, and the thing that can
judge my endings by meaning is the local model (Ollama, qwen2.5:7b). On 2026-12-14 night nothing was listening on its
port and 640 of my endings sat unread. It was installed, held the model the reader asks for, and was not running:
nothing in the house started it. My own 2026-12-09 draft had written "a goal is filed to start it at login" and
nobody did, which is a note standing where a mechanism should be.

What this does, and only this (walk-a43456570116):
- ``is_up`` is a real request with a short timeout, not an open port: a server that holds the port and never answers
  is not up (Taleb).
- ``ensure_running`` starts ``ollama serve`` (the server, never a model) when it is down, waits a short time for a
  real answer, and says which of five things happened. The cooldown stamp is written BEFORE the spawn, so two
  runners racing cannot both spawn and a spawn that crashes is not retried on every message (Minsky).
- A start leaves a line in a log he can read, naming the program it ran (Schneier, Dekker).

What it does not do: judge anything, download a model, or change any Windows startup setting. The persistent
"start at login" setting is a setting of his machine and stays his to allow.
"""

from __future__ import annotations

import http.client
import os
import shutil
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path
from typing import Callable

from divineos.core.paths import divineos_home

TAGS_URL = "http://localhost:11434/api/tags"
COOLDOWN_SECONDS = 600
WAIT_SECONDS = 25
POLL_SECONDS = 1.0


def is_up(url: str = TAGS_URL, timeout: float = 1.5) -> bool:
    """True only when the server answers a real request in time; an open port that never replies is not up."""
    try:
        parts = urllib.parse.urlsplit(url)
        if parts.scheme != "http" or not parts.hostname:
            return (
                False  # only a plain local web address is ever asked; never a file or custom scheme
            )
        connection = http.client.HTTPConnection(parts.hostname, parts.port or 80, timeout=timeout)
        try:
            connection.request("GET", parts.path or "/")
            status: int = connection.getresponse().status
        finally:
            connection.close()
        return 200 <= status < 300
    except (OSError, ValueError, http.client.HTTPException):
        return False


def ollama_exe() -> str | None:
    """The server program: the standard install location first, then the path; None when it is not installed."""
    local = os.environ.get("LOCALAPPDATA")
    if local:
        standard = Path(local) / "Programs" / "Ollama" / "ollama.exe"
        if standard.is_file():
            return str(standard)
    return shutil.which("ollama")


def start_log_path() -> Path:
    return divineos_home() / "ollama_start.log"


def _stamp_path() -> Path:
    return divineos_home() / "ollama_start.stamp"


_NOTE = "[start-note] "


def _log(line: str) -> None:
    path = start_log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as sink:
        sink.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {_NOTE}{line}\n")


def last_start_line() -> str | None:
    """The newest of OUR notes in the start log, or None when nothing has ever tried.

    The server writes its own request lines into the same file, so the last line of the file is usually a web
    request and not the note that a start was attempted (found by running it for real, 2026-12-15)."""
    path = start_log_path()
    if not path.is_file():
        return None
    notes = [ln for ln in path.read_text(encoding="utf-8").splitlines() if _NOTE in ln]
    return notes[-1].replace(_NOTE, "") if notes else None


def _spawn(exe: str) -> bool:
    """Start the server in its own background process, no window, output to the log. Never inside a test run."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    flags = 0
    if sys.platform == "win32":
        flags = (
            subprocess.DETACHED_PROCESS
            | subprocess.CREATE_NEW_PROCESS_GROUP
            | subprocess.CREATE_NO_WINDOW
        )
    path = start_log_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as sink:
        subprocess.Popen(  # noqa: S603 - a fixed argument list, no text from anyone
            [exe, "serve"],
            stdin=subprocess.DEVNULL,
            stdout=sink,
            stderr=sink,
            creationflags=flags,
            close_fds=True,
        )
    return True


def _read_stamp() -> float | None:
    try:
        return float(_stamp_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def ensure_running(
    *,
    is_up: Callable[[], bool] = is_up,
    spawn: Callable[[str], object] = _spawn,
    exe: Callable[[], str | None] = ollama_exe,
    now: Callable[[], float] = time.time,
    sleep: Callable[[float], None] = time.sleep,
    cooldown: float = COOLDOWN_SECONDS,
    wait: float = WAIT_SECONDS,
) -> str:
    """Make sure the model server answers. One of: up, started, could-not-start, not-installed, recently-tried.

    "started" is returned only when the server actually answered after the spawn. "recently-tried" means a start
    was attempted inside the cooldown and is not repeated, so a broken install cannot spawn a process a message.
    """
    if is_up():
        return "up"
    program = exe()
    if program is None:
        _log("model server is not installed; nothing was started")
        return "not-installed"
    last = _read_stamp()
    if last is not None and now() - last < cooldown:
        return "recently-tried"
    # Stamped BEFORE the spawn: two runners racing cannot both spawn, and a spawn that raises still counts.
    _stamp_path().parent.mkdir(parents=True, exist_ok=True)
    _stamp_path().write_text(str(now()), encoding="utf-8")
    _log(f"start attempted with {program}")
    spawn(program)
    deadline = now() + wait
    while now() < deadline:
        sleep(POLL_SECONDS)
        if is_up():
            _log("the model server answered after the start")
            return "started"
    _log("the model server did not answer after the start")
    return "could-not-start"
