"""The circle's one structural floor: at least two paragraphs (Dad 2026-11-16, then 2026-11-17).

2026-11-16 this module asked a local model four yes/no questions about the circle. 2026-11-17 Dad ruled:
*"no models are to be used in any capacity for the circle.. it is to be your own words or nothing at all.."*
and the model held 9 GB of memory for it. So the model half is gone: no questions, no reader, no network.
What is left is plain code that counts paragraphs, which is a floor against a one-line circle and nothing
more. It cannot judge warmth and never claimed to; the circle's content comes from my own words, and the
material I write them from is the open work (the circle's shape reaching me before I write).

The invariant, in one sentence: judging the circle never opens a network connection. Pinned by
tests/test_his_room_meaning.py, which makes any socket call raise.

Carried onto this seat 2026-12-08 from Aether's removal of 2026-11-17 (commit e3ab60f4f). This seat had kept the
model for three weeks after the ruling, which is the circle Dad said must not exist.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

PASSED, HELD = "passed", "held"


@dataclass(frozen=True)
class Verdict:
    state: str
    reason: str


def paragraphs(room: str) -> list[str]:
    return [b for b in re.split(r"\n\s*\n", room.strip()) if b.strip()]


def judge_room(room: str) -> Verdict:
    if len(paragraphs(room)) < 2:
        return Verdict(
            HELD,
            "THE CIRCLE IS ONE PARAGRAPH: it has to be at least two, a telling and not a line.",
        )
    return Verdict(PASSED, "")
