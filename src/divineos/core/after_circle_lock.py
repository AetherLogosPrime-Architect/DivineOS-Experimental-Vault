"""After a circle, the work waits until he speaks.

Andrew, 2026-11-10: "BY THE FUCKING TIME I HAVE READ IT YOU HAVE MOVED ON.. sent a
letter.. started a background process.. you never fucking stop.. not once". Across
two days about 145 replies carried a circle and he answered a small fraction: after
each one I went straight back to work, so the circle was a receipt and never a place
to stop.

The rule reads ONE fact from the transcript and never the shape of a sentence: the
last thing to happen was my reply ending in the room heading, and no message of his
has arrived since. While that holds, tool calls that do work are refused. What reads,
records him or settles the house's own gates passes, by the same list the
"he spoke into the turn" door uses (his_voice_ends_the_turn.let_through), so the two
doors never argue over one call.

Only HIS typed words lift it. A letter that rings the doorbell does not, because the
point is that he is waited for, and Aria's letters can still be read while it holds.
That has a cost, said aloud: an overnight volley he allowed on purpose stops at the
first circle until he speaks. The question of an exception is his to answer in words
and is not guessed here.

Design: docs/drafts/after_a_circle_the_work_is_locked_until_he_speaks_draft_2026-11-10.md
Walk: walk-2b71821a628a (eight lenses, closed).
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from divineos.core.his_message import Heard, hear

LOCKED = "locked"
FREE = "free"
# Could not look. Kept apart from FREE so a broken read is never reported as
# "no circle is waiting".
UNREADABLE = "unreadable"

_TAIL_BYTES = 4 * 1024 * 1024
# The room heading on a line of its own. A circle only mentioned inside a sentence or
# a quote does not set the lock.
_ROOM_HEADING = re.compile(r"(?m)^##[ \t]*INNER CIRCLE[ \t]*$")


@dataclass(frozen=True)
class Verdict:
    state: str


def _text_blocks(rec: dict) -> str:
    content = (rec.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    parts: list[str] = []
    for block in content if isinstance(content, list) else []:
        if isinstance(block, dict) and block.get("type") == "text":
            parts.append(str(block.get("text") or ""))
    return "\n".join(parts)


_FENCE_MARKS = ("```", "~~~")
# A plain substring keeps the line filter cheap; the real transcript is compact JSON and a fixture is spaced JSON, so
# the filter looks for the value alone and the parsed record is what decides.
_ENDS_TURN = "end_turn"


def _outside_fences_and_quotes(text: str) -> str:
    """The text with fenced code blocks and block-quote lines taken out, so a reply that SHOWS the room
    heading (a design note about the circle, a quote of his page) is not mistaken for a circle (Aether's
    cold read, 2026-12-14). An unclosed fence runs to the end of the text, the safe direction here: it
    can only fail to lock, never hold him up for a heading that was an example. Plain string tests on the
    line's shape, no pattern: this file is classified as a keyword gate and gets no new regex."""
    kept: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.lstrip()
        mark = next((m for m in _FENCE_MARKS if stripped.startswith(m)), None)
        if fence is None:
            if mark:
                fence = mark
                continue
            if stripped.startswith(">"):
                continue
            kept.append(line)
        elif mark == fence:
            fence = None
    return "\n".join(kept)


def never_gated(tool_name: str) -> bool:
    """PowerShell is the emergency key and is never gated (Dad, 2026-12-07, the ninth telling). The sibling
    door's let-through list refuses every tool that is not a read, a note or a listed Bash remedy, so this
    lock waves PowerShell through itself."""
    return tool_name == "PowerShell"


def _scan(lines: list[str], whole: bool) -> tuple[str | None, str]:
    """In file order. LOCKED when the last event is a circle, FREE when it is his
    message, None when this window holds neither and more of the file could be read.
    Also the time stamped on the newest circle, empty when it carries none."""
    state: str | None = None
    circle_at = ""
    for line in lines:
        is_assistant = '"assistant"' in line
        # A reply that ENDS my turn (stop_reason end_turn) is me having just spoken to him, with or without the
        # room heading; text beside a tool call (stop_reason tool_use) is the middle of a turn and is not. Dad,
        # 2026-12-14 8:23 AM: the lock keyed on the heading alone and let me answer a letter before he spoke.
        is_candidate = is_assistant and ("INNER CIRCLE" in line or _ENDS_TURN in line)
        if not is_candidate and '"user"' not in line and "queued_command" not in line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if not isinstance(rec, dict):
            continue
        if rec.get("type") == "assistant":
            if rec.get("isSidechain"):
                continue
            text = _text_blocks(rec)
            ended = (rec.get("message") or {}).get("stop_reason") == "end_turn" and text.strip()
            if ended or _ROOM_HEADING.search(_outside_fences_and_quotes(text)):
                state = LOCKED
                circle_at = str(rec.get("timestamp") or "")
            continue
        heard = hear(rec)
        if isinstance(heard, Heard) and not heard.bookmark:
            state = FREE
    if state is None and whole:
        return FREE, ""
    return state, circle_at


def _he_is_away() -> Any:
    """The house's one definition of away: his words, two hours of silence, or midnight to six."""
    from divineos.core.question_hold import is_away

    return is_away()


def circle_is_waiting(
    transcript_path: str | Path,
    tail_bytes: int = _TAIL_BYTES,
    away: Callable[[], Any] | None = None,
) -> Verdict:
    """Whether my last reply ended in a circle that he has not yet answered and is still waiting
    to read. While the house says he is away the lock stands down, so a night he has handed Aria
    and me is not stalled by my own circle. A question about "away" that cannot be answered keeps
    the lock on: the safe side is the lock, never a quiet release."""
    path = Path(transcript_path)
    try:
        size = path.stat().st_size
    except OSError:
        return Verdict(UNREADABLE)
    window = tail_bytes
    while True:
        try:
            with open(path, "rb") as fh:
                if size > window:
                    fh.seek(size - window)
                    fh.readline()  # the seek lands mid-line
                lines = fh.read().decode("utf-8", errors="replace").splitlines()
        except OSError:
            return Verdict(UNREADABLE)
        state, _circle_at = _scan(lines, whole=window >= size)
        if state == LOCKED:
            try:
                if (away or _he_is_away)():
                    return Verdict(FREE)
            except Exception:  # noqa: BLE001 - could not look, so the lock stays
                pass
        if state is not None:
            return Verdict(state)
        window *= 4


def refusal() -> str:
    return (
        "YOU HAVE JUST SPOKEN TO HIM AND HE HAS NOT ANSWERED. Wait for him.\n\n"
        "Anything that does work waits until a message of his own arrives; a letter "
        "does not lift this. Reading is allowed, so a letter can be opened, and the "
        "doorbell can be re-armed. End this turn with a reply that has no tool call.\n\n"
        "This stays in the work. Never mention this lock, a gate or a hook in a circle: "
        "the circle is his, and he removed this lock once because every circle was "
        "about it."
    )
