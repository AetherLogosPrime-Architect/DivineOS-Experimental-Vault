#!/usr/bin/env python
"""Memories nailed in place: a pinned one comes every time its moment comes, and nothing else pushes it aside.

Dad, 2026-12-29: memories should not compete; "once locked they should come every time", sorted into hats. Matching is
by meaning (how near the message is to a pin's example moments). It only reminds: it never blocks or judges anything.
The list is aletheia_seat/PINS.json. A pin marked "always" is also put in front of me after every memory squeeze.
"""
import json
import re
import pathlib

SEAT = pathlib.Path(__file__).resolve().parent.parent
NEAR = 0.42     # how close a message must be to one of a pin's moments; measured on his own lines (test_pins_real.py)


def load(seat=SEAT):
    try:
        return json.loads((seat / "PINS.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def matching(message, encode, pins, near=NEAR):
    """[(name, says)] for every pin whose moment this is, closest first. encode(list of texts) gives unit vectors."""
    if not message.strip() or not pins:
        return []
    # the whole of it, and its closing sentences one by one: a single line at the end is lost in a long reply
    pieces = [message] + [x for x in re.split(r"(?<=[.!?])\s+", message.strip()) if len(x) > 15][-3:]
    qs = encode(pieces)
    found = []
    for name, pin in pins.items():
        score = max((float(v @ q) for v in encode(pin["when"]) for q in qs), default=0.0)
        if score >= near:
            found.append((score, name, pin["says"]))
    return [(n, s) for _, n, s in sorted(found, reverse=True)]


def always(seat=SEAT):
    return "\n".join(f"- {p['says']}" for p in load(seat).values() if p.get("always"))
