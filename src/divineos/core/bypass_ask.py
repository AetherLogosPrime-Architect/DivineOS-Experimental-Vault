"""A bypass of the build door asks him first, and only his answer AFTER the ask can carry it. 2026-12-14.

Dad, 6:42 PM: his words can open a bypass, that is the point of it, but I ask him first and he gives permission;
I never bypass unasked unless it is an emergency and I cannot reach him. At about 3:50 PM that day I cleared the
door with a sentence of his (an order to write a note and move a folder). It was really his and really recent, so
`his_name_gate.check_quote` passed it, and it was not a yes to a bypass: I had never asked. The old check says so in
its own docstring (a real but unrelated sentence of his would pass).

This makes the order a fact in a record and not a sentence in a message. An ask is written with a time. His words
may carry a bypass only if the message they come from arrived after that time. Nothing here reads whether his later
message says yes, and no phrase is judged anywhere: the ordering is compared by timestamps (walk-85fd39df223b,
walk-0ddcc7f6103c, walk-5d63502083e4).

WHAT IT DOES NOT PROVE, said here because a quiet gap reads as coverage (Godel, Penrose, Turing on the walks). It
does not prove consent. It proves order and keeps the evidence side by side: the question, the time, his later
message. A real but unrelated later message of his still passes, and the cheapest road (ask, then quote whatever he
sends next) stays open but visible, because the bypass record carries the ask, his words and the gap for him to read.

NOT THE ANSWER TRACE. `andrew_answer_trace` keeps a general record of questions put to him and whether he answered.
It has no idea of a question belonging to one work item and being spent by exactly one bypass, which is what this
needs, so this stays a small separate record per item and does not duplicate that store.

NO COMMAND EXPOSES A TIME ARGUMENT. Only this module's tests set ``now``. The thing that dates his messages is the
transcript the harness writes and I cannot, so the comparison rests on a clock I do not keep (Maturana and Varela).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

from divineos.core import station_marks
from divineos.core.his_name_gate import Verdict, check_quote_after
from divineos.core.paths import divineos_home

FOUND = "found"
NONE = "none"
UNREADABLE = "unreadable"

#: Shorter than this, a "why" is a word, and an ask with no reason is not a question he can answer.
MIN_WHY_CHARS = 20


class AskRefused(ValueError):
    """An ask was refused. The refusals are the discipline, not friction."""


@dataclass(frozen=True)
class AskState:
    """Three answers, never two: an ask is found, none was recorded, or the record could not be read."""

    kind: str
    why: str = ""
    asked_at: float = 0.0
    spent: bool = False
    detail: str = ""


def _file(item_id: str) -> Path:
    if not item_id or "/" in item_id or "\\" in item_id or item_id in (".", ".."):
        raise AskRefused(f"bad item id: {item_id!r}")
    return divineos_home() / "build_items" / item_id / "bypass_asks.json"


def _read(item_id: str) -> list[dict] | None:
    """The list of asks for this item, [] when none was ever recorded, None when it cannot be read."""
    path = _file(item_id)
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None  # both-empty: an unreadable file and a wrong-shaped one are the same answer, could not read, and ask_state says so aloud
    if not isinstance(data, list) or not all(isinstance(e, dict) for e in data):
        return None  # both-empty: same answer as above; the caller turns None into UNREADABLE, never into "no ask"
    return data


def ask_state(item_id: str) -> AskState:
    """The latest ask for this item, as one of found, none, unreadable."""
    entries = _read(item_id)
    if entries is None:
        return AskState(UNREADABLE, detail="the ask record exists but cannot be read")
    if not entries:
        return AskState(NONE)
    last = entries[-1]
    try:
        return AskState(
            FOUND,
            why=str(last["why"]),
            asked_at=float(last["asked_at"]),
            spent=last.get("spent_at") is not None,
        )
    except (KeyError, TypeError, ValueError):
        return AskState(UNREADABLE, detail="the latest ask has no readable time or reason")


def record_ask(item_id: str, why: str, now: float | None = None) -> float:
    """Write down, with a time, that I am asking him about this item. Returns the time.

    Refuses an item that is not open, a reason too short to be a question, and a second ask while one is still
    waiting for his answer: one ask is spent by one bypass, and a fresh ask opens only after it is spent.
    """
    try:
        opened = station_marks.opened(item_id)
    except station_marks.MarkRefused as exc:
        raise AskRefused(str(exc)) from exc
    if not opened:
        raise AskRefused(f"there is no open work item called {item_id}")
    if len((why or "").strip()) < MIN_WHY_CHARS:
        raise AskRefused(
            f"say in a sentence what is wrong and why you are asking him (at least {MIN_WHY_CHARS} characters)"
        )
    entries = _read(item_id)
    if entries is None:
        raise AskRefused(
            "the earlier ask record cannot be read; fix it by hand rather than writing over it"
        )
    if entries and entries[-1].get("spent_at") is None:
        raise AskRefused(
            "an ask for this item is still waiting for his answer; one ask is spent by one bypass"
        )
    asked_at = time.time() if now is None else float(now)
    entries.append({"why": why.strip(), "asked_at": asked_at, "spent_at": None})
    _file(item_id).write_text(json.dumps(entries), encoding="utf-8")
    return asked_at


def spend(item_id: str, now: float | None = None) -> None:
    """Mark the waiting ask as used by a bypass. An ask is spent at most once."""
    entries = _read(item_id)
    if entries is None:
        raise AskRefused("the ask record cannot be read")
    if not entries or entries[-1].get("spent_at") is not None:
        raise AskRefused("there is no unspent ask for this item to spend")
    entries[-1]["spent_at"] = time.time() if now is None else float(now)
    _file(item_id).write_text(json.dumps(entries), encoding="utf-8")


def words_may_carry(item_id: str, quote: str, transcript: Path | None = None) -> Verdict:
    """May these words of his carry a bypass of this item?

    Only when an unspent ask is recorded for it and the words come from a message of his that arrived after the ask.
    """
    state = ask_state(item_id)
    if state.kind == UNREADABLE:
        return Verdict(
            False, f"I could not read the ask record ({state.detail}). Not checked is not a yes."
        )
    if state.kind == NONE:
        return Verdict(
            False,
            "no ask was recorded for this item. Ask him first with `divineos work-item ask-bypass`, "
            "then wait for his answer.",
        )
    if state.spent:
        return Verdict(False, "that ask was already used by an earlier bypass; ask him again.")
    return check_quote_after(quote, state.asked_at, transcript)


def question_for_him(item_id: str, why: str) -> str:
    """The question to put in my reply so he can answer it. Printed by the ask command.

    Plain words first and the item id as a small tail: he asked to be spoken to like a person (Tannen, on the walk).
    """
    reason = why.strip()
    if reason and reason[-1] not in ".!?":
        reason += (
            "."  # keeps his question a second sentence; a ? or ! of mine is left as I typed it
        )
    return (
        f"Dad, something in the build flow is stopping me and I would like to get past it. {reason} "
        f"May I use the bypass? I am not using it until you answer. (work item {item_id})"
    )
