"""Queue each reply ending at Stop, read it off the reply path, and keep the counts honest.

Observer only: it never blocks and never speaks into the chat. Design and slots:
docs/drafts/the_closing_line_observer_queues_endings_and_reads_them_off_the_reply_path_draft_2026-12-09.md
(walk-ab10dcf4543e; Aria's cold read added the append-only files, the reply hash on every line, the gap count,
and the refusal when the queue shrank).

Why a queue: the end-of-reply doorbell has a 9 second budget and several surfaces were left behind inside it, so a
model reading six questions per reply cannot live there. The Stop surface only appends a line; ``run_queue`` asks
the model later, with the same seam the reader already has (``ask_fn(prompt) -> str | None``).

What it must never do: count a queued ending as clean without a result line. A model that cannot answer leaves the
line read-blind and counted, shown in the summary as ``could not read``, never as a pass.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from dataclasses import dataclass

from divineos.core import os_file_lock
from divineos.core.closing_line_reader import QUESTIONS, ending_of, read_closing_line
from divineos.core.paths import state_dir

_HIS_KEPT = 600


class QueueShrank(RuntimeError):
    """The queue has fewer lines than it had at the last run, so something was removed from it."""


def _dir():
    return state_dir("closing-line-observer")


def queue_path():
    return _dir() / "queue.jsonl"


def results_path():
    return _dir() / "results.jsonl"


def _seen_path():
    return _dir() / "queue_lines_seen.count"


def _lines(path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def _rows(path) -> list[dict]:
    """Every row of an append-only file. A torn FINAL line (no newline yet, not JSON) is a write in flight and is
    left for next time; a broken line anywhere else raises, because that is something removed or changed.

    Ported from Aria's 31beeb4ca (her walk-8df969fb1204) so both seats read the queue the same way.
    """
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    rows: list[dict] = []
    for number, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except ValueError:
            if number == len(lines) - 1 and not text.endswith("\n"):
                continue
            raise
    return rows


def _append(path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def enqueue(reply: str, his_message: str, seat: str) -> bool:
    """Append the ending of this reply with its hash. No model is asked here."""
    ending = ending_of(reply or "")
    if not ending:
        return False
    stamp = time.time()
    reply_hash = hashlib.sha256((reply or "").encode("utf-8")).hexdigest()[:16]
    _append(
        queue_path(),
        {
            "key": f"{reply_hash}:{stamp}",
            "t": stamp,
            "seat": seat,
            "reply_hash": reply_hash,
            "ending": ending,
            "his": (his_message or "").strip()[:_HIS_KEPT],
        },
    )
    return True


@dataclass(frozen=True)
class RunResult:
    read: int
    blind: int
    flagged: int


def _done_keys() -> set[str]:
    return {row["key"] for row in _rows(results_path())}


def run_queue(ask_fn) -> RunResult:
    """Read every queued ending that has no result yet. Refuses if the queue shrank since the last run."""
    queue = _rows(queue_path())
    seen_file = _seen_path()
    seen = int(seen_file.read_text(encoding="utf-8").strip()) if seen_file.is_file() else 0
    if len(queue) < seen:
        raise QueueShrank(
            f"the queue holds {len(queue)} lines and held {seen} at the last run; "
            "something was removed from it, so nothing is read until that is looked at"
        )
    done = _done_keys()
    read = blind = flagged = 0
    for row in queue:
        if row["key"] in done:
            continue
        verdict = read_closing_line(row["ending"], row["his"], ask_fn)
        _append(
            results_path(),
            {
                "key": row["key"],
                "reply_hash": row["reply_hash"],
                "read_at": time.time(),
                "stops": verdict.stops,
                "yes": list(verdict.yes_questions),
                "blind": verdict.could_not_read,
                "ending": row["ending"],
            },
        )
        read += 1
        blind += 1 if verdict.could_not_read else 0
        flagged += 1 if verdict.stops else 0
    seen_file.parent.mkdir(parents=True, exist_ok=True)
    seen_file.write_text(str(len(queue)), encoding="utf-8")
    return RunResult(read=read, blind=blind, flagged=flagged)


def reader_lock_path():
    return _dir() / "reader.lock"


def _shown_path():
    return _dir() / "shown.json"


def _unread() -> int:
    return len(_rows(queue_path())) - len(_rows(results_path()))


def drain(ask_fn) -> RunResult | None:
    """Read what is unread, once, holding the reader lock. None means nothing was read.

    Two cases return None and both leave the endings unread and visibly counted: another reader holds the lock, or
    the model does not answer a trivial question. A down model must not stamp every ending "could not read" for
    good, because a stamped ending is never read again (walk-27ac167c24fd, Schneier and Hoare).
    """
    try:
        with os_file_lock.held(reader_lock_path(), wait_seconds=0):
            if ask_fn("Answer with the single word yes.") is None:
                return None
            return run_queue(ask_fn)
    except os_file_lock.LockBusy:
        return None


def _runner_command() -> list[str]:
    from divineos.core.memory_saved_warm import _runner_python

    return [_runner_python(), "-m", "divineos.core.closing_line_observer", "--run"]


def _spawn_runner() -> None:
    """Start the reader in the background with no window, so the table never waits on a model."""
    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP  # type: ignore[attr-defined]
    _dir().mkdir(parents=True, exist_ok=True)
    out = (_dir() / "reader.out").open("ab")
    subprocess.Popen(  # noqa: S603 - fixed argument list, our own module
        _runner_command(),
        stdout=out,
        stderr=out,
        stdin=subprocess.DEVNULL,
        creationflags=flags,
        close_fds=True,
    )


def spawn_reader(spawn=_spawn_runner) -> bool:
    """Start a background read when something is unread and no reader holds the lock. True means one was started.

    The lock question can be stale by the next line, which is harmless: a runner that cannot take the lock exits.
    """
    if _unread() <= 0 or not os_file_lock.is_free(reader_lock_path()):
        return False
    spawn()
    return True


_BACKLOG = 5


def why_unread(*, model_is_up: bool, last_start: str | None) -> str:
    """Say WHICH cause when endings pile up, not both (walk-a43456570116, Dekker and Hofstadter).

    The line used to read "the reader is working in the background, or the model is down": it named both
    causes, so it could never be wrong, and it was read past for days while the model sat switched off."""
    if model_is_up:
        return "the reader is working in the background"
    tried = last_start if last_start else "nothing has tried to start it yet"
    return f"the model is not running; the last time it was started: {tried}"


def run_background() -> None:
    """What the background reader does: make sure the model is running, then read. The reader is spawned at the
    table, off the reply path, so a model start here never touches the Stop budget."""
    from divineos.core import model_server
    from divineos.core.post_reader import ollama_ask

    model_server.ensure_running()
    drain(ollama_ask)


def table_line() -> str:
    """One plain line for my table: blind reads and flagged endings once each, and a backlog while it lasts.

    Said as what was found, never as a verdict: the reader false-alarmed on a good ending the morning it was built.
    An empty string means nothing new to say, and only ever that.
    """
    results = _rows(results_path())
    shown_path = _shown_path()
    shown = json.loads(shown_path.read_text(encoding="utf-8")) if shown_path.is_file() else {}
    parts: list[str] = []
    blind = sum(1 for r in results if r["blind"])
    if blind > shown.get("blind", 0):
        parts.append(
            f"The closing-line reader could not read {blind} of my endings (the model did not answer); "
            "those are NOT passes."
        )
    flagged = [r for r in results if r["stops"]]
    for r in flagged[shown.get("flagged", 0) :]:
        parts.append(
            f'The reader flagged an ending of mine ({", ".join(r["yes"])}): "{r["ending"][:160]}". '
            "It may be wrong; Dad and Aria judge it, not the reader."
        )
    unread = _unread()
    if unread >= _BACKLOG:
        from divineos.core import model_server

        why = why_unread(
            model_is_up=model_server.is_up(timeout=0.5), last_start=model_server.last_start_line()
        )
        parts.append(f"{unread} of my endings are still unread ({why}).")
    shown_path.parent.mkdir(parents=True, exist_ok=True)
    shown_path.write_text(json.dumps({"blind": blind, "flagged": len(flagged)}), encoding="utf-8")
    return " ".join(parts)


def table_text() -> str:
    """What the table prints: start the reader if something is unread, then say what it found.

    Each half has its own guard and a failure is said in words. An empty line would read as a clean pass, so the
    only empty result is a line with nothing new in it. Ported from Aria's 31beeb4ca (walk-8df969fb1204, Dennett).
    """
    problems: list[str] = []
    try:
        spawn_reader()
    except Exception as exc:  # noqa: BLE001 - said aloud, never silently passed
        problems.append(f"could not start the closing-line reader ({type(exc).__name__}: {exc})")
    try:
        line = table_line()
    except Exception as exc:  # noqa: BLE001 - said aloud, never silently passed
        problems.append(
            f"could not read what the closing-line reader found ({type(exc).__name__}: {exc})"
        )
        line = ""
    return " ".join(p for p in [line, *problems] if p)


def summary() -> str:
    """The counts, with what could not be read first. A line with no result is shown as unread, never as passed."""
    queued = len(_rows(queue_path()))
    results = _rows(results_path())
    blind = sum(1 for r in results if r["blind"])
    parts = []
    if blind:
        parts.append(f"Could not read {blind} (the model did not answer); those are NOT passes.")
    parts.append(
        f"closing-line observer: {queued} queued, {len(results)} read, {queued - len(results)} unread."
    )
    parts.append(
        "It reads only endings that reached the end of a reply, never a turn that was only tool calls."
    )
    for r in [r for r in results if r["stops"]][-5:]:
        parts.append(f"  flagged ({', '.join(r['yes'])}): {r['ending'][:160]}")
    return "\n".join(parts)


__all__ = [
    "QUESTIONS",
    "QueueShrank",
    "RunResult",
    "drain",
    "enqueue",
    "queue_path",
    "reader_lock_path",
    "results_path",
    "run_queue",
    "spawn_reader",
    "summary",
    "table_line",
]


if __name__ == "__main__":
    if "--run" in sys.argv:
        run_background()
