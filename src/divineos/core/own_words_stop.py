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
from dataclasses import dataclass
from pathlib import Path

from divineos.core.his_words_door import MIN_SIGNAL_WORDS
from divineos.core.memory_linkage import MemoryLinkagePayload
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

    The memory echo used to block at Stop: 108 of 252 Stop deliveries on Aether's seat on 2026-11-14 (43%).
    The Stop door now leaves it here and the next prompt's memory-link surface prints it once. A session's
    list is capped at PENDING_KEEP items, a session untouched for a day is dropped, an empty message is
    never stored, and the write is a temp file swapped in. Two writes in the same instant can lose one;
    that race is accepted and named rather than hidden. (Carried from Aether's e88428529.)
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


def my_words(records: list[dict], _genuine_user_text) -> str:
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


# The house's two closing headings (a reply ends in a SUMMARY and an INNER CIRCLE). Uppercase on purpose: a work
# reply with its own "## Summary of results" keeps its words. They are read here only to choose which text is
# embedded, never to judge, block or score a reply.
_CLOSING_HEADING = re.compile(r"^[ \t]*##[ \t]+(?:SUMMARY|INNER CIRCLE)\b", re.MULTILINE)


def work_part(text: str) -> str:
    """The text to search for cards: the part before the first closing heading, if that part is long enough.

    Measured 2026-12-13 by two graders on a blind sheet: the cards the work part of a reply brings up fit better and
    are less vague than the cards the full reply brings up, because the closing circle is all feeling words and drags
    the search toward feelings whatever the work was. When there is no heading, or the part before it is too short to
    search on (a reply that is only the circle IS the circle), the whole text is searched exactly as before.
    """
    cut = _CLOSING_HEADING.search(text)
    if cut is None:
        return text
    head = text[: cut.start()].strip()
    if len(re.findall(r"[a-zA-Z']+", head)) < MIN_REPLY_WORDS:
        return text
    return head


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


def _search_his_words(
    reply_windows: list[str], his_look, reply: str
) -> tuple["_HisWordsHit | None", str, float]:
    """His raw words that bear on my reply: (the best passage or None, why a search failed, best score seen).

    At most one passage. A passage whose opening words already sit in my reply is skipped: when I quote him
    the search finds that same passage near 1.0 and would tell me what I just said. A search that could not
    run is reported, never read as "nothing"."""
    flat = " ".join(reply.lower().split())
    chosen: _HisWordsHit | None = None
    trouble = ""
    best_seen = 0.0
    for window in reply_windows:
        door = his_look(window)
        if not door.looked:
            trouble = door.reason
            continue
        best_seen = max(best_seen, door.nearest or 0.0)
        for hit in door.hits:
            opening = " ".join(hit.passage.text.lower().split())[:80]
            if opening in flat:
                continue
            if chosen is None or hit.score > chosen.similarity:
                chosen = _HisWordsHit(hit.passage.text, hit.score, hit.passage.day)
    return chosen, trouble, best_seen


@dataclass(frozen=True)
class _HisWordsHit:
    """A passage of his raw words, in the four attributes hand_back reads from any memory.

    Not a MemoryLinkagePayload: that type names the seven stores the link indexes, and his raw-words
    corpus is searched by its own door (his_words_door), not by the retriever."""

    content: str
    similarity: float
    path_or_ref: str
    source: str = "his_words"


def hand_back(
    text: str,
    session_id: str,
    state_file: Path | None = None,
    log_file: Path | None = None,
    retrieve=None,
    his_look=None,
) -> tuple[str, str | None]:
    """Return (state, message). state is 'found', 'nothing', 'skipped' or 'could-not-look'.

    `his_look` searches his raw words with my reply (his_words_door.look). It is live only on the real
    path, the way lane_state is: a caller that injects `retrieve` gets no search of his corpus unless it
    injects this too. Dad 2026-09-26: "my words AND your words should trigger it"."""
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
        if his_look is None:
            from divineos.core.his_words_door import look as his_look
    else:
        lane_state = dict
    started = time.perf_counter()
    best: dict[str, MemoryLinkagePayload] = {}
    searched = work_part(text)
    for window in windows(searched):
        for payload in retrieve(window, None):
            key = _key(payload)
            if key not in best or payload.similarity > best[key].similarity:
                best[key] = payload
    his_hit, his_trouble, his_best = None, "", 0.0
    if his_look is not None:
        his_hit, his_trouble, his_best = _search_his_words(windows(text), his_look, text)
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
    # His words keep one reserved place: his passages and my memories score in different spaces, so
    # ranking them against each other by raw similarity lets a dense lane crowd him out by accident.
    his_fresh = [his_hit] if his_hit is not None and _key(his_hit) not in shown else []
    others = [
        p for k, p in sorted(best.items(), key=lambda kv: -kv[1].similarity) if k not in shown
    ]
    fresh = his_fresh + others[: MAX_ITEMS - len(his_fresh)]
    row = {
        "t": time.time(),
        "state": "found" if fresh else "nothing",
        "hits": [
            {"lane": p.source, "sim": round(p.similarity, 2), "ref": p.path_or_ref} for p in fresh
        ],
        "seconds": round(time.perf_counter() - started, 1),
        "words": len(text.split()),
        # Whether the card search read only the work part. If the house ever changes its closing headings the
        # rule silently stops cutting and the lane falls back to whole-text behaviour that nobody would notice;
        # a day of zero cuts in this log says the format drifted (Aether's read, 2026-12-13).
        "cut": searched != text,
    }
    if his_look is not None:
        row["his_nearest"] = round(his_best, 2)
    if his_trouble and not fresh:
        _log(
            {"t": time.time(), "state": "could-not-look", "why": f"his_words: {his_trouble}"},
            log_file,
        )
        return "could-not-look", f"his_words: {his_trouble}"
    _log(row, log_file)
    if not fresh:
        return "nothing", None
    _save_shown(session_id, shown | {_key(p) for p in fresh}, state_file)
    lines = []
    for p in fresh:
        gist = " ".join(p.content.split())
        limit = 400 if p.source == "his_words" else 180
        gist = gist[:limit].rstrip() + "..." if len(gist) > limit else gist
        tag = f"{p.source}, {p.similarity:.2f}"
        if p.source == "letter":
            tag += ", for me to think with, never to quote to him"
        if p.source == "his_words":
            tag = f"his words, {p.path_or_ref}, {p.similarity:.2f}"
        where = f" ({p.path_or_ref})" if p.path_or_ref and p.source != "his_words" else ""
        lines.append(f"- [{tag}] {gist}{where}")
    message = (
        "WHAT I JUST SAID BROUGHT THIS UP. The memory link searched my own words, not his, and this is "
        "what it holds that bears on them:\n"
        + "\n".join(lines)
        + "\nIf it bears on what I just said or am about to do, I open its source and act on it now, and "
        "tell him in plain words if it changes anything. If it does not bear, I say why in one sentence "
        "and go on. It is for me to think with; I never quote it back to him as proof I used it."
    )
    if his_fresh:
        message += (
            "\nThe 'his words' line is his own, dated, as he wrote it. He asked for it to be brought to me "
            "so he does not have to repeat himself: I may quote it back to him only with what I have to "
            "say about it attached, never just mirrored."
        )
    if his_trouble:
        message += f"\nHis words could not be searched this time: {his_trouble}"
    return "found", message
