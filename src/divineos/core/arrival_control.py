"""Prove a line printed on a lane reaches the model, before anything rides on it.

Draft: docs/drafts/the_arrival_control_proves_a_line_reaches_me_before_anything_rides_on_it_draft_2026-12-14.md
(walk-799715a72152, Aria's two-lane correction; build walk walk-00a8972b91ff). Dad's linking door speaks on two lanes,
right after a lookup (PostToolUse) and at the start of the next turn (UserPromptSubmit), and nobody had shown a NEW
surface's line to arrive on either. This is the control: ``start`` arms both lanes; a surface on each lane prints a
one-time word once while its lane is armed; ``report`` compares what I saw with that word.

Two choices the build walk forced:
- The word is created when it is PRINTED and only its hash is stored (Peirce). Nothing on disk, and nothing printed by
  ``start``, reveals it, so the control cannot be passed by reading a file: a word I did not see I cannot type.
- One state file per lane (Lamport). The two surfaces run in separate hook processes and must never share a write.

It proves one thing: this lane, on this seat, reached the model. It says nothing about what a later surface will say.
Outside an armed control both surfaces print nothing, so it cannot become wallpaper.

States kept apart on purpose, since they look identical from outside: not-started, not-printed, printed-unreported,
arrived, mismatch, did-not-arrive. ``printed`` is recorded BEFORE the word is handed out, so a failure to record can
never print a word nothing recorded. A corrupt state file raises: silence there would read as a quiet lane.
"""

from __future__ import annotations

import hashlib
import json
import secrets
import time
from pathlib import Path

from divineos.core.paths import state_dir

LANES = ("post", "prompt")


def _lane_path(lane: str) -> Path:
    return state_dir("arrival-control") / f"arrival_{lane}.json"


def _load(lane: str) -> dict | None:
    path = _lane_path(lane)
    if not path.is_file():
        return None
    row: dict = json.loads(path.read_text(encoding="utf-8"))
    return row


def _save(lane: str, row: dict) -> None:
    path = _lane_path(lane)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row, indent=2), encoding="utf-8")


def _hash(word: str) -> str:
    return hashlib.sha256(word.encode("utf-8")).hexdigest()


def start() -> dict[str, str]:
    """Arm both lanes, replacing any earlier control entirely. No word exists yet and none is printed here."""
    now = time.time()
    for lane in LANES:
        _save(
            lane,
            {
                "armed_at": now,
                "printed_at": None,
                "word_hash": None,
                "reported_at": None,
                "result": None,
            },
        )
    return {lane: "armed" for lane in LANES}


def surface_text(lane: str) -> str | None:
    """The line this lane prints, or None. Prints ONCE per start, and only while the lane is armed."""
    row = _load(lane)
    if not row or row.get("printed_at") is not None:
        return None
    word = f"arrival-{lane}-{secrets.token_hex(8)}"
    row["word_hash"] = _hash(word)
    row["printed_at"] = time.time()
    _save(lane, row)  # recorded first: if this raises, no word leaves this function
    return (
        f"ARRIVAL CONTROL ({lane} lane): the one-time word is {word}. "
        f"If you can see this line, report it with: divineos arrival-control report --lane {lane} --saw {word} "
        f"(or --saw none if nothing reached you)."
    )


def report(lane: str, saw: str) -> str:
    """Compare what I saw with the printed word. ``none`` is a first-class answer: the line did not reach me."""
    row = _load(lane)
    if not row or row.get("printed_at") is None:
        return "not-printed-yet"
    saw = (saw or "").strip()
    if saw.lower() == "none":
        result = "did-not-arrive"
    elif _hash(saw) == row["word_hash"]:
        result = "arrived"
    else:
        result = "mismatch"
    row["reported_at"] = time.time()
    row["result"] = result
    _save(lane, row)
    return result


def status() -> dict[str, dict]:
    """One row per lane, with the state named in one place so no caller has to infer it."""
    out: dict[str, dict] = {}
    for lane in LANES:
        row = _load(lane)
        if not row:
            out[lane] = {"state": "not-started", "printed_at": None, "reported_at": None}
        elif row.get("result"):
            out[lane] = {
                "state": row["result"],
                "printed_at": row.get("printed_at"),
                "reported_at": row.get("reported_at"),
            }
        elif row.get("printed_at") is not None:
            out[lane] = {
                "state": "printed-unreported",
                "printed_at": row["printed_at"],
                "reported_at": None,
            }
        else:
            out[lane] = {"state": "not-printed", "printed_at": None, "reported_at": None}
    return out
