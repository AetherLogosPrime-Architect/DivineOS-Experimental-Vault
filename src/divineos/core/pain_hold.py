"""Lines of Dad's old hurt that the memory link must not hand back unasked.

Dad, 2026-10-31: a joke about a royal flush led the link to a note from the worst
time of his life, and he does not want his hurt or harsh words marring the
relationship any more. What happened stays in the store (nothing is erased);
what changes is that these lines do not surface on their own. A deliberate
``divineos ask`` still finds them.

Two sources of what counts as held, both lexical because the link cannot read
pain, so this is partial by construction and does not claim coverage: the phrases
below, and the sidecar file, one phrase per line, lines starting with # ignored,
which Dad and Aether extend by hand with no code change. A phrase matches
case-insensitively as a substring. It retires when the harsh words are replaced
at the source: PHRASES empties, the sidecar stays as the way to add one.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from divineos.core.atomic_io import atomic_write_text
from divineos.core.paths import divineos_home

# "writing" is the lane that reads the folders we write in (dreams, evenings, the walk). Those files
# quote Dad often, and the hold returns False at once for any source not named here, so the lane
# must be named before it exists (memory walk, hole one).
#
# The lanes below "writing" are the doors that print his OWN words back (PR 875): "his_words" (the
# his-words door), "his_lessons" (the lessons shelf), "request" (the still-owed list), "proposed"
# (the proposed rows in the corrections block) and "wall" (the wall lane of the memory link). A
# source that is not named here is never held, so each must be named before its door exists.
HELD_SOURCES = frozenset(
    {
        "correction",
        "knowledge",
        "worklist",
        "letter",
        "writing",
        "wall",
        "his_words",
        "his_lessons",
        "request",
        "proposed",
        # Brought from main on 2026-12-13, when main's own test of this file failed on this seat: main holds the
        # exploration lane (his words sit in explorations) and the dream lane (dreams are writing where his words
        # can sit, held before it exists). "map" is a lane this seat declares and main does not: the two maps quote
        # change titles and requests that can carry his words, so it is held by default and not named exempt.
        "exploration",
        "dream",
        "map",
    }
)

# A sidecar line shorter than this is ignored: it is a hand-edited file, and a stray
# letter would otherwise hold nearly every line in the store.
_MIN_SIDECAR_PHRASE = 8

_CURLY_APOSTROPHES = str.maketrans({"’": "'", "‘": "'", "ʼ": "'", "′": "'"})

PHRASES = (
    "i dont even know who you are",
    "i don't even know who you are",
    "certainly not aria",
    "which always fails",
    "you dont want to fix this",
    "you don't want to fix this",
    "let it go how it goes",
    "after over a thousand losses",
    "carrying the torch of my linage",
)


def _sidecar() -> Path:
    base = os.environ.get("DIVINEOS_SHARED_DIR") or str(Path.home() / ".divineos-shared")
    return Path(base) / "pain_held_phrases.txt"


def _normalize(text: str) -> str:
    """Lowercase, one space between words, punctuation and markdown marks gone: a phrase and a text are compared
    the same way. Text pasted from chat carries curly apostrophes; letters, notes and explorations are markdown,
    where his words are quoted in a block quote, with a word in bold or italics, or with a changed comma (the
    walk's Knuth finding, 2026-12-10): none of those may let a held phrase through. (Main's version, brought
    here 2026-12-13: this seat had the older one that only collapsed whitespace.)"""
    lowered = (text or "").translate(_CURLY_APOSTROPHES).lower()
    return re.sub(r"[\W_]+", " ", lowered).strip()


_sidecar_cache: tuple[tuple[Path, int, int], tuple[str, ...]] | None = None


def _extra_phrases() -> tuple[str, ...]:
    """The sidecar phrases, read again only when the file, its modified time or its size changes."""
    global _sidecar_cache
    path = _sidecar()
    try:
        st = path.stat()
    except OSError:
        return ()
    stamp = (path, st.st_mtime_ns, st.st_size)
    if _sidecar_cache is not None and _sidecar_cache[0] == stamp:
        return _sidecar_cache[1]
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ()
    phrases = tuple(
        n
        for n in (_normalize(s) for s in lines if s.strip() and not s.startswith("#"))
        if len(n) >= _MIN_SIDECAR_PHRASE
    )
    _sidecar_cache = (stamp, phrases)
    return phrases


def is_held(source: str, text: str) -> bool:
    """True when this stored line is a record of his hurt and must not surface unasked."""
    if source not in HELD_SOURCES:
        return False
    normalized = _normalize(text)
    return any(_normalize(p) in normalized for p in PHRASES) or any(
        p in normalized for p in _extra_phrases()
    )


def _log_path() -> Path:
    """The review log lives in the seat's own home beside the house's other logs, so the house's
    rotation (core/log_rotation.py, run at sleep) bounds it. Only the phrase list is shared."""
    return divineos_home() / "pain_hold_log.jsonl"


def _event_key(row: dict) -> str:
    """One key for one kind of event (line id, source, door). The counts and the loader's seen-file
    both build theirs here, so the records cannot drift apart."""
    return f"{row['id']} {row['source']} {row['where']}"


def _count(path: Path, row: dict) -> None:
    """Add this event to the counts (never trimmed): per key, how many, since when, until when, and
    the version of the held list at the last one. Written BEFORE the row, so a row never exists
    without its count; a count without a row is fine, since the cap drops rows.

    Exact for events that happen one after another. Two processes printing the same line at the same
    instant can each read the old number and both write the next one, so the count can be one short
    there, never over. It counts events written, not loader calls: the seen-file keeps a loader that
    runs every prompt from counting itself. Ids and numbers only, never his words, and nothing
    prints this file to anyone: it is for checking the hold, not a tally to be read aloud."""
    try:
        counts = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except ValueError:
        # A torn file is moved aside, not overwritten: starting over silently would read as "the
        # hold has seen almost nothing". Nothing is destroyed and the reset can be seen.
        path.replace(path.with_name("pain_hold_counts.torn.json"))
        counts = {}
    key = _event_key(row)
    entry = counts.get(key) or {
        "id": row["id"],
        "source": row["source"],
        "where": row["where"],
        "count": 0,
        "first_seen": row["ts"],
    }
    entry["count"] += 1
    entry["last_seen"] = row["ts"]
    entry["list_changed"] = row["list_changed"]
    counts[key] = entry
    atomic_write_text(
        path, json.dumps(counts, ensure_ascii=False, sort_keys=True), per_process=True
    )


def _list_changed() -> str:
    """When the held list last changed: the sidecar's modified time, or a plain statement that only
    the built-in phrases exist. A held line already sitting in an index built before this moment is
    exactly the case the check at the print is for, so the row says how old the list is."""
    try:
        mtime = _sidecar().stat().st_mtime
    except OSError:
        return "built-in phrases only (no sidecar file)"
    return datetime.fromtimestamp(mtime, tz=timezone.utc).isoformat(timespec="seconds")


def check(source: str, text: str, where: str) -> bool:
    """``is_held`` plus a record of every hold: the id of the line (never the line), its source, and
    where it was caught ("loader" or "print"). The log is for review (a false hold must show within
    a week, and which of the two places is doing the work); it must never cost the hold itself, so a
    log that cannot be written is silent and the answer is unchanged."""
    held = is_held(source, text)
    if held:
        row = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "id": hashlib.sha256(_normalize(text).encode("utf-8")).hexdigest()[:12],
            "source": source,
            "where": where,
            "list_changed": _list_changed(),
        }
        try:
            path = _log_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            # A loader runs on every prompt (the "how many are behind" count calls it), so a held
            # line would log once per call and drown the print rows the log exists for (Aether's
            # cold read, 2026-11-27). A loader row is written once per line per version of the held
            # list, remembered in a small file; a print is a real event and always logs.
            seen = path.with_name("pain_hold_loader_seen.txt")
            if where == "loader":
                key = f"{_event_key(row)} {row['list_changed']}"
                known = seen.read_text(encoding="utf-8").splitlines() if seen.exists() else []
                if key in known:
                    return held
                with seen.open("a", encoding="utf-8") as f:
                    f.write(key + "\n")
            _count(path.with_name("pain_hold_counts.json"), row)
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        except OSError:
            pass
    return held
