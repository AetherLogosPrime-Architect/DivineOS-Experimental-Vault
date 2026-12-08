"""The memory link writes down what it actually brought, at the moment it brings it.

A verdict ("wrong book", "right book") is about one item for ONE situation. The situation the ranker searches on is
``synthesize_topic(prompt, recent_context)``, and it used to be thrown away after the turn; ``explain_turn`` re-scores
from the prompt (with no recent context) and can differ from what arrived. So a verdict made later would bind to a
guess. This keeps the situation as it ran. Design:
docs/drafts/the_memory_link_keeps_what_it_actually_brought_draft_2026-12-07.md.

A WITNESS, NOT A JUDGE. It ranks nothing, filters nothing, marks nothing, and carries no "used" or "helpful" field.
One JSON line per retrieval, append-only, per seat, in ``divineos_home()``. Each row says which seat and which home it
opened, so a record can never be mistaken for the other seat's.

ONE FILE PER DOOR PER DAY (``memory_link_record_<door>_<date>.jsonl``), because two writers appending to one file tore
lines in the hold log (about 3% measured), and these rows are near four kilobytes. A reader must skip a line that does
not parse and say how many it skipped.

HIS WORDS. The topic IS his message with the recent context in front of it, so keeping the topic keeps his words.
They live in ONE field (``topic_text``, cut to 600 characters) and no other field copies them.

A WRITE NEVER BREAKS A TURN, and never fails quietly: it says so on stderr and the turn goes on.
"""

from __future__ import annotations

import base64
import hashlib
import json
import sys
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any

TOPIC_CHARS = 600


def _home() -> Path:
    from divineos.core.paths import divineos_home

    return Path(divineos_home())


def _seat() -> str:
    from divineos.core.sibling_audit_rounds import this_seat

    return this_seat() or "unknown"


def _file_for_today(home: Path, door: str) -> Path:
    return home / f"memory_link_record_{door}_{time.strftime('%Y-%m-%d', time.gmtime())}.jsonl"


def _append_line(path: Path, line: str) -> None:
    """One write, placed at the end by the system itself (the opener the night letter measured on 2026-12-07:
    the C runtime's append on Windows is seek-then-write, and eight racing processes lost whole rows)."""
    from divineos.core.night_letter import _append_once

    path.parent.mkdir(parents=True, exist_ok=True)
    _append_once(path, (line + "\n").encode("utf-8"))


def _vector_fields(vector: Any) -> dict[str, Any]:
    if vector is None:
        return {
            "topic_vector": None,
            "dim": 0,
            "vector_missing_because": "the embedder did not run, so the situation has no vector",
        }
    import numpy as np

    flat = np.asarray(vector, dtype=np.float16).ravel()
    return {"topic_vector": base64.b64encode(flat.tobytes()).decode("ascii"), "dim": int(flat.size)}


def content_key_hash(content_key: str) -> str:
    """A short stable identity for a wording (the key itself is the whole normalised text)."""
    return hashlib.sha256((content_key or "").encode("utf-8")).hexdigest()[:16]


def item_row(payload: Any, position: int, content_key: str) -> dict[str, Any]:
    return {
        "source": str(payload.source),
        "id": payload.id,
        "content_key": content_key_hash(content_key),
        "tier": str(payload.tier),
        "similarity": round(float(payload.similarity), 6),
        "composite_rank": round(float(payload.composite_rank), 6),
        "position": position,
    }


def write(
    door: str,
    *,
    topic_text: str,
    topic_vector: Any,
    embedding_model: str,
    prompt_chars: int,
    shown: Sequence[dict[str, Any]],
    passed_not_shown: Sequence[dict[str, Any]],
    ended_because: str | None = None,
) -> Path | None:
    """Append one row and return its path, or None when it could not be written (said on stderr).

    ``ended_because`` is set when the retrieval gave up before it searched ("the link ran and brought nothing",
    "it was never called" and "it gave up" are three different facts, and only the first has empty lists
    without a reason)."""
    try:
        home = _home()
        row = {
            "situation_id": hashlib.sha256(
                f"{time.time_ns()}|{door}|{topic_text}".encode()
            ).hexdigest()[:16],
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "seat": _seat(),
            "home": str(home),
            "door": door,
            "embedding_model": embedding_model,
            "topic_text": (topic_text or "")[:TOPIC_CHARS],
            "prompt_chars": int(prompt_chars),
            "ended_because": ended_because,
            **_vector_fields(topic_vector),
            "shown": list(shown),
            "passed_not_shown": list(passed_not_shown),
        }
        path = _file_for_today(home, door)
        _append_line(path, json.dumps(row, ensure_ascii=False))
        return path
    except Exception as exc:  # noqa: BLE001 - a record never breaks the turn, and never fails quietly
        print(
            f"[memory_link_record] could not write the record for door {door!r} "
            f"({type(exc).__name__}: {exc}); this retrieval has no record",
            file=sys.stderr,
        )
        return None
