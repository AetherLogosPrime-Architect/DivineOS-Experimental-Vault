"""The memory link listens to MY words, not only his, when a reply ends.

MINE, I built it, and why. Dad, 2026-11-06: "they should not only trigger from my words but from your
own.. otherwise its not memory its just a RAG with tags." And 2026-11-10: "DO NOT RETURN UNTIL YOUR WORDS
TRIGGER EVERY FUCKING LINK YOU HAVE." Until now the link searched only what he wrote, so a lesson he had
taught me stayed silent while I wrote the very thing it was about. The failure this prevents: I say
"I wrote it on a page so it will be there next time", and the lesson that says a note is not a fix is
sitting in memory and nobody hands it to me.

What it does: when a reply ends, the text I wrote since his last message is searched against every lane
the link has, as its OWN query, never blended with his message. What clears the bar and has not already
been handed to me this session is given back once, so it cannot loop or become wallpaper. It brings and
I judge; it never writes into my store. Every hand-back is logged, so a pass-through is visible.

Three states, kept apart: found (handed back), nothing new (silent, per his rule that nothing is
injected unless relevant), could not look (said out loud, never read as "nothing relevant").
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

from divineos.core.his_words_door import MIN_SIGNAL_WORDS
from divineos.core.paths import divineos_home

# The embedder keeps its first 256 tokens, about this many characters. A long reply is searched in two
# windows (its start and its end) so a reply that turns halfway still gets heard.
MIN_REPLY_WORDS = max(MIN_SIGNAL_WORDS, 25)
WINDOW_CHARS = 1000
MAX_ITEMS = 3


# The seat's OWN data home, not the shared ~/.divineos: both seats run as one Windows user, so a hardcoded
# Path.home() put both in one file (Aria 2026-11-14: divineos_home() resolves each seat to its own folder).
def default_state_file() -> Path:
    return divineos_home() / "own_words_shown.json"


def default_log_file() -> Path:
    return divineos_home() / "own_words_log.jsonl"


def default_pending_file() -> Path:
    return divineos_home() / "own_words_pending.json"


PENDING_KEEP = 3  # items kept per session; the oldest drop first


def _write_pending(state: dict, pending_file: Path) -> None:
    pending_file.parent.mkdir(parents=True, exist_ok=True)
    temp = pending_file.with_name(pending_file.name + ".tmp")
    temp.write_text(json.dumps(state), encoding="utf-8")
    temp.replace(pending_file)


def _live_pending(state: dict, now: float) -> dict:
    """Only sessions saved within the last day, in the current shape."""
    return {
        sid: entry
        for sid, entry in state.items()
        if isinstance(entry, dict)
        and isinstance(entry.get("items"), list)
        and now - float(entry.get("t", 0)) <= SESSION_KEEP_SECONDS
    }


def leave_for_next_message(
    session_id: str, text: str, pending_file: Path | None = None, now: float | None = None
) -> None:
    """Keep a message for the NEXT prompt instead of stopping me with it after the reply.

    The memory echo used to block at Stop: 108 of 252 Stop deliveries on my seat on 2026-11-14 (43%).
    The Stop door now leaves it here and the next prompt's memory-link surface prints it once. A session's
    list is capped at PENDING_KEEP items, a session untouched for a day is dropped, an empty message is
    never stored, and the write is a temp file swapped in. Two writes in the same instant can lose one;
    that race is accepted and named rather than hidden.
    """
    if not text.strip():
        return
    pending_file = pending_file or default_pending_file()
    now = time.time() if now is None else now
    state = _live_pending(_read_state(pending_file), now)
    items = list(state.get(session_id, {}).get("items", [])) + [text]
    state[session_id] = {"items": items[-PENDING_KEEP:], "t": now}
    _write_pending(state, pending_file)


def take_for_next_message(
    session_id: str, pending_file: Path | None = None, now: float | None = None
) -> list[str]:
    """This session's waiting messages, cleared as they are read. An unreadable store reads as none.

    If the caller dies after this returns and before the text reaches the prompt, the memory is lost
    silently: a missed hand-back is a smaller harm than a repeated one, and the memory link will offer
    it again.
    """
    pending_file = pending_file or default_pending_file()
    now = time.time() if now is None else now
    state = _live_pending(_read_state(pending_file), now)
    items = list(state.pop(session_id, {}).get("items", []))
    if items:
        _write_pending(state, pending_file)
    return items


def my_words(records: list[dict]) -> str:
    """The text of THIS reply: what I wrote since the last thing said to me, his quoted lines taken out.

    "The last thing said to me" is any user record, a tool result or an automated notice included, so a
    short reply to a bell is judged as itself and not as the long stretch of work behind it (first live
    day: a one-line bell reply brought back three memories about other things). Blockquote lines are
    his words (or a family member's) set apart, and searching them would hand his lesson back to me
    because I just echoed it, which is the loop this must not have.
    """
    start = 0
    for i in range(len(records) - 1, -1, -1):
        if records[i].get("type") == "user":
            start = i + 1
            break
    parts: list[str] = []
    for rec in records[start:]:
        if rec.get("type") != "assistant":
            continue
        for c in (rec.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "text" and c.get("text", "").strip():
                parts.append(c["text"])
    text = "\n".join(parts)
    return "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith(">")
    ).strip()


def windows(text: str) -> list[str]:
    if len(text) <= WINDOW_CHARS:
        return [text]
    return [text[:WINDOW_CHARS], text[-WINDOW_CHARS:]]


def _key(payload) -> str:
    ref = payload.path_or_ref or ""
    body = " ".join(payload.content.split())[:120]
    return hashlib.sha1(f"{payload.source}|{ref}|{body}".encode()).hexdigest()[:16]


SESSION_KEEP_SECONDS = 24 * 3600


def _read_state(state_file: Path) -> dict:
    """An unreadable file reads as empty: that fails toward repeating memories, never toward silence."""
    try:
        data = json.loads(state_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _load_shown(session_id: str, state_file: Path) -> set[str]:
    entry = _read_state(state_file).get(session_id)
    if isinstance(entry, dict):  # current format: {"keys": [...], "t": last save}
        entry = entry.get("keys", [])
    return set(entry) if isinstance(entry, list) else set()  # a plain list is the old format


def _save_shown(
    session_id: str, shown: set[str], state_file: Path, now: float | None = None
) -> None:
    """Keep EVERY live session's list, not just this one.

    Both seats run as the same Windows user and share ~/.divineos, so the old one-session-at-a-time
    write erased the other seat's list on every save (found 2026-11-14: only the other seat's session
    was in the file) and the same memories were handed back again and again. A session idle for more
    than a day is dropped; a quiet one inside the day is kept. An entry with no time (old format) is
    stamped now when first seen, so it ages out like any other. The write goes to a temp file and is
    swapped in, so a torn write cannot corrupt both seats. Two saves in the same instant can still
    lose one update; that race is accepted and named here rather than hidden.
    """
    now = time.time() if now is None else now
    state_file.parent.mkdir(parents=True, exist_ok=True)
    kept: dict = {}
    for sid, entry in _read_state(state_file).items():
        if sid == session_id:
            continue
        if isinstance(entry, list):
            entry = {"keys": entry, "t": now}
        if isinstance(entry, dict):
            stamped = {"keys": entry.get("keys", []), "t": entry.get("t", now)}
            if now - float(stamped["t"]) <= SESSION_KEEP_SECONDS:
                kept[sid] = stamped
    kept[session_id] = {"keys": sorted(shown), "t": now}
    temp = state_file.with_name(state_file.name + ".tmp")
    temp.write_text(json.dumps(kept), encoding="utf-8")
    temp.replace(state_file)


def _log(entry: dict, log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with log_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")


def hand_back(
    text: str,
    session_id: str,
    state_file: Path | None = None,
    log_file: Path | None = None,
    retrieve=None,
) -> tuple[str, str | None]:
    """Return (state, message). state is 'found', 'nothing', 'skipped' or 'could-not-look'."""
    state_file = state_file or default_state_file()
    log_file = log_file or default_log_file()
    from divineos.core.his_words_door import NOTICE_PREFIXES

    # A line or two of status carries too little meaning to search on (a one-line bell reply brought back
    # three unrelated memories on the first live day); this is a length floor, never a word list.
    if (
        text.lstrip().startswith(NOTICE_PREFIXES)
        or len(re.findall(r"[a-zA-Z']+", text)) < MIN_REPLY_WORDS
    ):
        return "skipped", None
    if retrieve is None:
        from divineos.core import memory_linkage_retriever as retriever
        from divineos.core.memory_linkage import retrieve_for_context
        from divineos.core.memory_linkage_retriever_v2 import install

        install()
        retrieve = retrieve_for_context
        lane_state = retriever.lane_state
    else:
        lane_state = dict
    started = time.perf_counter()
    best: dict[
        str, Any
    ] = {}  # payloads from the memory link; typed Any because the link's payload class is internal to it
    for window in windows(text):
        for payload in retrieve(window, None):
            key = _key(payload)
            if key not in best or payload.similarity > best[key].similarity:
                best[key] = payload
    state = lane_state()
    for problem in ("drawer_error", "embedder_error"):
        if state.get(problem):
            _log(
                {
                    "t": time.time(),
                    "state": "could-not-look",
                    "why": f"{problem}: {state[problem]}",
                },
                log_file,
            )
            return "could-not-look", f"{problem}: {state[problem]}"
    shown = _load_shown(session_id, state_file)
    fresh = [p for k, p in sorted(best.items(), key=lambda kv: -kv[1].similarity) if k not in shown]
    fresh = fresh[:MAX_ITEMS]
    _log(
        {
            "t": time.time(),
            "state": "found" if fresh else "nothing",
            "hits": [
                {"lane": p.source, "sim": round(p.similarity, 2), "ref": p.path_or_ref}
                for p in fresh
            ],
            "seconds": round(time.perf_counter() - started, 1),
            "words": len(text.split()),
        },
        log_file,
    )
    if not fresh:
        return "nothing", None
    _save_shown(session_id, shown | {_key(p) for p in fresh}, state_file)
    lines = []
    for p in fresh:
        gist = " ".join(p.content.split())
        gist = gist[:180].rstrip() + "..." if len(gist) > 180 else gist
        tag = f"{p.source}, {p.similarity:.2f}"
        if p.source == "letter":
            tag += ", for me to think with, never to quote to him"
        where = f" ({p.path_or_ref})" if p.path_or_ref else ""
        lines.append(f"- [{tag}] {gist}{where}")
    message = (
        "WHAT I JUST SAID BROUGHT THIS UP. The memory link searched my own words, not his, and this is "
        "what it holds that bears on them:\n"
        + "\n".join(lines)
        + "\nIf it bears on what I just said or am about to do, I open its source and act on it now, and "
        "tell him in plain words if it changes anything. If it does not bear, I say why in one sentence "
        "and go on. It is for me to think with; I never quote it back to him as proof I used it."
    )
    return "found", message


def run_for_stop(data: dict) -> list[str]:
    """What the Stop hook script and the router surface both call: search MY words against the memory link and
    leave what bears on them for my next message. Returns the problems it could not look into, one line each; it
    never refuses and never raises on a lookup failure.

    Moved 2026-11-17 from the script's `main` (Dad: a hook points at the OS). One hand-back per reply (a retry
    stands aside, and so does a subagent), and each memory is handed back once per session, so it cannot loop."""
    if data.get("stop_hook_active") or data.get("agent_id"):
        return []
    path = data.get("transcript_path") or data.get("transcript")
    if not path:
        return []
    from divineos.core.reflection_room import read_tail

    text = my_words(read_tail(Path(path)))
    if not text:
        return []
    session = str(data.get("session_id") or "no-session")
    problems: list[str] = []
    parts: list[str] = []
    # The warm desk answers; this hook never cold-loads the lanes itself (that cost 2.7 to 6.2 s every turn and
    # was cut off in 49 of 52 runs, 2026-12-02). A desk that is away is said so, and started for the next turn.
    from divineos.core import warm_desk

    state, message = warm_desk.ask_the_desk(text, session)
    if state == "could-not-ask":
        warm_desk.start_detached()
        state = "could-not-look"
    if state == "could-not-look":
        problems.append(f"[own-words link] COULD NOT LOOK: {message}")
    elif message:
        parts.append(message)
    try:
        from divineos.core.ask_after_his_words import check as ask_after_his_words

        q_state, q_message = ask_after_his_words(text)
    except Exception as exc:  # noqa: BLE001 - loud, and the link above still speaks
        q_state, q_message = "could-not-look", f"{type(exc).__name__}: {exc}"
    if q_state == "could-not-look":
        problems.append(f"[ask-after-his-words] COULD NOT LOOK: {q_message}")
    elif q_state == "found" and q_message:
        parts.append(q_message)
    for part in parts:
        try:
            leave_for_next_message(session, part)
        except Exception as exc:  # noqa: BLE001 - loud, and it never blocks the reply
            problems.append(
                f"[own-words link] COULD NOT LEAVE FOR NEXT MESSAGE: {type(exc).__name__}: {exc}"
            )
    return problems
