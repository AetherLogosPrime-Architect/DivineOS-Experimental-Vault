"""Do we already have it? A scan of the saved Change Map, by words and by PR number.

Dad, 2026-11-01: "i say do we have X or we need X (forgetting we have it) and the map gets scanned ... you find it
and say we already did this dad, its in PR #512 ... then i can type it into the map and it pops up." Old changes are
set in stone, so a map that is a few days old is fine for them; the map says on its face when it was taken.

The data is a copy of the Change Map's own table (title, status, kind, a one-line "what it is", a one-line "what it
did") saved at ~/.divineos-shared/maps/change_map.json, or the file named by DIVINEOS_CHANGE_MAP. This module reads
it and never writes it. Refreshing the copy is a separate piece (the map does not update itself yet).

HOW IT MATCHES: whole words from the question against the title, the "what it is" line and the "what it did" line,
a title hit counting most. Common words are dropped. This is a lexical scan, so it can miss a change that describes
the topic in other words and can match one that merely shares a word; the result prints the matched words so a wrong
match is visible, and a hit is a pointer to read, not a verdict.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

_STOP = frozenset(
    "a an and are as at be by do does for from have has how i in is it its of on or our so that the "
    "this to we what when where which who with you your need want already got get".split()
)


def data_path() -> Path:
    override = os.environ.get("DIVINEOS_CHANGE_MAP")
    if override:
        return Path(override)
    return Path.home() / ".divineos-shared" / "maps" / "change_map.json"


def load() -> dict:
    """The saved map: {"as_of": ..., "prs": [...]}. Raises FileNotFoundError when it was never saved."""
    saved: dict = json.loads(data_path().read_text(encoding="utf-8"))
    return saved


def _words(text: str) -> set[str]:
    return {
        w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if w not in _STOP and len(w) > 2
    }


def find(question: str, limit: int = 8) -> tuple[list[tuple[int, dict, list[str]]], str]:
    """(hits, as_of): hits are (score, change, matched words), best first."""
    saved = load()
    wanted = _words(question)
    scored: list[tuple[int, dict, list[str]]] = []
    for pr in saved.get("prs", []):
        title = _words(pr.get("t", ""))
        body = _words(pr.get("is", "")) | _words(pr.get("did", ""))
        hit_title = sorted(wanted & title)
        hit_body = sorted((wanted & body) - title)
        score = 3 * len(hit_title) + len(hit_body)
        if score:
            scored.append((score, pr, hit_title + hit_body))
    scored.sort(key=lambda row: (-row[0], -int(row[1].get("n", 0))))
    return scored[:limit], str(saved.get("as_of", ""))


def show(number: int) -> tuple[dict | None, str]:
    saved = load()
    for pr in saved.get("prs", []):
        if int(pr.get("n", -1)) == number:
            return pr, str(saved.get("as_of", ""))
    return None, str(saved.get("as_of", ""))
