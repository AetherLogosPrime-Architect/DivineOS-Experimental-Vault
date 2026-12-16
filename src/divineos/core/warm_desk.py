"""The warm desk: one process that keeps the memory link's lanes loaded and answers the end-of-turn search.

Why (Dad 2026-12-02: "keep the librarian at her desk"; walk-1711b24f52d2 and walk-94336eeaa46b): each Stop hook is a
fresh process, so the search paid the whole lane read every turn, 2.7 s on a quiet machine and about 6.2 s under
load, against a 6 s budget. It was cut off in 49 of 52 runs, so the link was effectively silent. The desk pays that
cost once.

The answer is made by the same function the cold path uses (``own_words_stop.hand_back``); the desk only holds the
warm lanes. A desk that cannot be asked returns ``could-not-ask`` in plain words, which is not the same as
"nothing close", and the lanes are rebuilt when older than ``LANES_MAX_AGE_SECONDS``, so a note learned later shows
up within that time (never claimed: "never behind")."""

from __future__ import annotations

import hashlib
import os
import socket
import subprocess
import sys
import time
from multiprocessing.connection import Client, Listener
from typing import Callable

LANES_MAX_AGE_SECONDS = 600
CONNECT_PROBE_SECONDS = 0.3
# A connect that timed out at the short probe is tried once more with this wait before anyone is called away:
# on Windows a REFUSED connect also takes about two seconds to fail, so a timeout alone cannot tell "nobody is
# listening" from "listening but slow". Waiting long enough turns the two into different answers.
CONNECT_RETRY_SECONDS = 3.0
# How many callers may wait while the desk is busy with one. The default of one dropped a second caller's
# connect, which read as a dead desk (measured 2026-12-14: one of four callers dropped at a 0.3 s busy desk).
LISTEN_BACKLOG = 16

AWAY = (
    "The librarian is away, so I searched nothing, which is not the same as finding nothing. "
    "The cause, as far as I can see: {why}."
)
BUSY = (
    "The memory helper was too busy to pick up, so I searched nothing, which is not the same as finding "
    "nothing. The cause, as far as I can see: {why}."
)


class Freshness:
    """Rebuilds the warm lanes when they are older than the limit, and only then."""

    def __init__(self, rebuild: Callable[[], None], clock: Callable[[], float] = time.time):
        self._rebuild = rebuild
        self._clock = clock
        self._built_at: float | None = None

    def before_answer(self) -> None:
        now = self._clock()
        if self._built_at is None or now - self._built_at > LANES_MAX_AGE_SECONDS:
            self._rebuild()
            self._built_at = now


class Desk:
    """Serves one question at a time over a local connection guarded by a shared key."""

    def __init__(
        self,
        handler: Callable[[str, str], tuple[str, str | None]],
        address,
        authkey: bytes,
        retire_when: Callable[[], bool] | None = None,
    ):
        self._handler = handler
        self._retire_when = retire_when
        self._listener = Listener(address, authkey=authkey, backlog=LISTEN_BACKLOG)
        self.address = self._listener.address
        self._closed = False

    def serve_forever(self) -> None:
        while not self._closed:
            try:
                conn = self._listener.accept()
            except Exception:  # noqa: BLE001 - a bad handshake must not end the desk; a closed listener does
                if self._closed:
                    return
                continue
            try:
                with conn:
                    text, session = conn.recv()
                    try:
                        conn.send(("ok", self._handler(text, session)))
                    except Exception as exc:  # noqa: BLE001 - said aloud to the asker, and the desk keeps serving
                        conn.send(("error", f"{type(exc).__name__}: {exc}"))
            except Exception:  # noqa: BLE001 - one broken asker never takes the desk down
                continue
            if self._retire_when is not None and self._retire_when():
                self.close()
                return

    def close(self) -> None:
        self._closed = True
        try:
            self._listener.close()
        except Exception:  # noqa: BLE001 - already closed
            pass


def code_fingerprint(paths) -> str:
    """A fingerprint of the source files the desk runs. A running desk holds the code it started with, so when
    this changes she answers the question in front of her and retires; the next ask starts a fresh one."""
    digest = hashlib.sha256()
    for path in paths:
        digest.update(str(path).encode("utf-8"))
        digest.update(path.read_bytes() if path.exists() else b"missing")
    return digest.hexdigest()


def _desk_code_files() -> list:
    from pathlib import Path

    here = Path(__file__).resolve().parent
    return [
        here / name
        for name in (
            "warm_desk.py",
            "own_words_stop.py",
            "memory_linkage_retriever.py",
            "memory_linkage_retriever_v2.py",
            "memory_linkage.py",
            "his_words_door.py",
        )
    ]


def ask(
    text: str, session: str, address, authkey: bytes, timeout: float = 4.0
) -> tuple[str, str | None]:
    """Ask the desk. Returns the same (state, message) ``hand_back`` returns, or why it could not be asked.

    Two ways of not reaching her, told apart because they need different things: ``could-not-ask`` means nobody
    is listening (so a desk is started); ``could-not-look`` means she is there and too busy to pick up (so none
    is started beside her, and nobody is told she is away). Dad 2026-12-14: the check failed 39 of 39 times
    before 7 PM and the one word "timed out" hid which it was."""
    try:
        # The short probe first: a live, free desk picks up at once. If it only TIMES OUT, that is not yet
        # evidence she is away, so wait once more, long enough for a refused connect to say refused.
        try:
            socket.create_connection(address, timeout=CONNECT_PROBE_SECONDS).close()
        except TimeoutError:
            try:
                socket.create_connection(address, timeout=CONNECT_RETRY_SECONDS).close()
            except TimeoutError:
                return "could-not-look", BUSY.format(
                    why=f"the connect timed out twice ({CONNECT_PROBE_SECONDS}s, then "
                    f"{CONNECT_RETRY_SECONDS}s), so she is too busy to pick up"
                )
            except OSError:
                return "could-not-ask", AWAY.format(why=f"nothing is listening at {address[1]}")
        except OSError:
            return "could-not-ask", AWAY.format(why=f"nothing is listening at {address[1]}")
        with Client(address, authkey=authkey) as conn:
            conn.send((text, session))
            if not conn.poll(timeout):
                return "could-not-look", BUSY.format(
                    why=f"she picked up but did not answer in {timeout:.0f} seconds"
                )
            kind, value = conn.recv()
    except Exception as exc:  # noqa: BLE001 - every other way of not reaching her reads as away, with the cause
        return "could-not-ask", AWAY.format(why=f"{type(exc).__name__}: {exc}")
    if kind == "ok":
        state, message = value
        return state, message
    return "could-not-ask", AWAY.format(why=value)


def _code_root():
    from pathlib import Path

    return Path(__file__).resolve().parent


def settings() -> tuple[tuple[str, int], bytes]:
    """The desk's address and key for THIS home. One desk per seat: another home hashes to another port, so
    Aria's lanes and mine are never served by one desk. Local to this machine, never reachable from outside it."""
    from divineos.core.paths import divineos_home

    # The code's location is part of the address: a trial copy that resolves to the same data home must not
    # reach a desk running another checkout's code (Aria's cold read, 2026-12-02).
    identity = f"{divineos_home()}|{_code_root()}"
    digest = hashlib.sha256(identity.encode("utf-8")).digest()
    return ("127.0.0.1", 20000 + int.from_bytes(digest[:2], "big") % 20000), digest


def ask_the_desk(text: str, session: str) -> tuple[str, str | None]:
    address, key = settings()
    return ask(text, session, address, key)


def start_detached() -> bool:
    """Start the desk in its own background process and return at once. It does nothing inside a test run, so a
    test can never leave a desk behind. The first turn after a start still reads 'away': the lanes take a few
    seconds to load, and saying so is better than waiting for them inside the hook."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    flags = 0
    if sys.platform == "win32":
        # Not DETACHED_PROCESS (2026-12-16): Windows ignores CREATE_NO_WINDOW beside it, so the old combination
        # opened a visible console for the venv launcher's child every time a Stop hook started the desk, and Dad
        # saw a Windows Terminal window each time. See the model server's start for the same fault.
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW
    # THE START LEAVES A TRACE (walk-f2e8f75980d3, Meadows): its output used to go nowhere, so a day in which the
    # check failed 39 times out of 39 left nothing to read about why. One line says a start was attempted and with
    # which Python; the new helper's own errors land in the same file.
    log = start_log_path()
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a", encoding="utf-8") as sink:
        sink.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} start attempted with {sys.executable}\n")
        sink.flush()
        subprocess.Popen(  # noqa: S603 - our own interpreter and module, no user text
            [sys.executable, "-m", "divineos.core.warm_desk"],
            stdin=subprocess.DEVNULL,
            stdout=sink,
            stderr=sink,
            creationflags=flags,
            close_fds=True,
        )
    return True


def start_log_path():
    """Where the start attempts and the new helper's own errors are written, one file per home."""
    from divineos.core.paths import divineos_home

    return divineos_home() / "warm_desk_start.log"


def run_desk() -> None:
    """The desk process: load the lanes once, then answer until stopped. If another desk already holds this
    address, this one exits quietly (one desk per seat)."""
    from divineos.core import own_words_stop
    from divineos.core.memory_linkage_retriever_v2 import drop_warm_lanes

    address, key = settings()
    freshness = Freshness(drop_warm_lanes)

    def handler(text: str, session: str) -> tuple[str, str | None]:
        freshness.before_answer()
        return own_words_stop.hand_back(text, session)

    started_with = code_fingerprint(_desk_code_files())
    try:
        desk = Desk(
            handler,
            address,
            key,
            retire_when=lambda: code_fingerprint(_desk_code_files()) != started_with,
        )
    except OSError:
        return
    # Load the lanes now, so the first real question finds them ready.
    own_words_stop.hand_back(
        "warming the lanes before the first real question arrives " * 3, "desk-warmup"
    )
    desk.serve_forever()


if __name__ == "__main__":
    run_desk()
