"""The memory link's shown-ledger: a card already in my context is offered once, until a compaction empties it.

Dad, 2026-12-13, 5:44 PM and 7:31 PM: what matters more than the size of a link message is that it does not keep
repeating while it is already in my context. Measured that day on my seat: 574 arrivals, 204 repeats (36 percent).

One small file per session, beside the init markers (`~/.divineos/session_init/<key>.link_shown.json`). The hook that
already fires at every compaction and deletes that session's markers (`.claude/hooks/session-init-reset-at-compaction.sh`)
deletes this file too, so there is NO counter of compactions here to drift, and a new session has a new key and never
inherits the last one's list. The key is the hook's own: the session id (first 40 characters), else a hash of the
transcript path (first 12).

The card key is source, path and the opening of the text, never the id, so one card filed twice under two ids is one
card. It does NOT join a note and its twin that were filed with different opening text (a correction and its worklist
mirror): that is a known limit, to be counted after this runs, not guessed.

This module knows keys and a file and nothing about retrieval, so the own-words lanes can adopt its key function later
without an import cycle. Design, walks and falsifier: docs/drafts/the_link_never_re_offers_what_is_in_context_and_prints_
enough_to_read_alone_draft_2026-12-13.md (SLICE 1 DECIDED); walk-05f6be3c2904 and walk-c7acbc854ed2.

Fails open and says so: an unreadable ledger returns None, and the caller shows everything and names the failure.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

SUFFIX = ".link_shown.json"
KEY_CHARS = 120
MAX_KEYS = 400


def session_key(payload: dict) -> str | None:
    """The hook's own key for this session, or None when the payload names neither a session nor a transcript, or the
    key could not be a file name (a path separator or a double dot must never reach the file system: Knuth, on the walk)."""
    sid = str(payload.get("session_id") or "").strip()
    if sid:
        key = sid[:40]
    else:
        transcript = str(payload.get("transcript_path") or "").strip()
        if not transcript:
            return None
        key = hashlib.sha1(transcript.encode()).hexdigest()[:12]
    if "/" in key or "\\" in key or ".." in key:
        return None
    return key


def _folder() -> Path:
    override = os.environ.get("DIVINEOS_SESSION_INIT_DIR")
    return Path(override) if override else Path.home() / ".divineos" / "session_init"


def ledger_path(key: str) -> Path:
    return _folder() / f"{key}{SUFFIX}"


def card_key(payload: Any) -> str:
    """One key for one card wherever it arrives: source, path and the opening of the text. Never the id."""
    body = " ".join(str(getattr(payload, "content", "") or "").split())[:KEY_CHARS]
    raw = f"{getattr(payload, 'source', '')}|{getattr(payload, 'path_or_ref', '') or ''}|{body}"
    return hashlib.sha1(raw.encode("utf-8")).hexdigest()[:16]


def load(key: str) -> dict[str, Any] | None:
    """The ledger for this session: {"keys": {card_key: time}, "empty_streak": n}. No file is an empty ledger;
    an unreadable one is None, so the caller can tell 'nothing shown yet' from 'could not look' (Hoare, on the walk)."""
    path = ledger_path(key)
    if not path.exists():
        return {"keys": {}, "empty_streak": 0}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or not isinstance(data.get("keys"), dict):
        return None
    streak = data.get("empty_streak")
    return {"keys": dict(data["keys"]), "empty_streak": streak if isinstance(streak, int) else 0}


def _write(key: str, data: dict[str, Any]) -> None:
    path = ledger_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    os.replace(tmp, path)


def record(key: str, card_keys: list[str]) -> None:
    """Add what was printed to this session's ledger (an unreadable file is replaced by a fresh one, and the turn that
    found it unreadable has already said so), reset the empty-turn count, keep only the newest MAX_KEYS."""
    data = load(key) or {"keys": {}, "empty_streak": 0}
    now = time.time()
    for k in card_keys:
        data["keys"][k] = now
    if len(data["keys"]) > MAX_KEYS:
        newest = sorted(data["keys"].items(), key=lambda kv: kv[1], reverse=True)[:MAX_KEYS]
        data["keys"] = dict(newest)
    data["empty_streak"] = 0
    _write(key, data)


def note_empty(key: str) -> int:
    """A turn where every card was already in context: how many such turns running, this one included."""
    data = load(key) or {"keys": {}, "empty_streak": 0}
    data["empty_streak"] = int(data.get("empty_streak", 0)) + 1
    _write(key, data)
    return int(data["empty_streak"])


def clear(key: str) -> None:
    """What the compaction hook does to the file; here for tests and for a caller that must clear in code."""
    try:
        ledger_path(key).unlink()
    except FileNotFoundError:
        pass
