"""What each of his open asks has received, shown under the ask without his asking. 2026-12-15.

Dad, 2026-12-14, 11:18 PM: if he asks again and gets minimal effort, it will go badly. He could not tell what an ask
got. Tonight every piece of work began to be tied to one of his rows with a sentence on how (core/station_marks.py);
this reads those ties back under the row, with the door's marks for each piece of work, any bypass, and "not recorded"
for what the house never wrote down (Aether: never "missing" for what nothing could record).

WHAT IT CLAIMS, and no more (walk-734e1a020e46, Dillahunty): a mark is "found" when the door's own check finds it. That
is presence, never quality. Only his words close an ask, and every row says so. Said in plain words for him, with the
piece of work's id only as a small tail (Tannen).

NEVER HIDES AN ASK (Taleb): the rows themselves print first and unconditionally from their own store; this part runs
inside its own guard, and a failure in it prints one line saying the effort could not be read.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from divineos.core import station_marks as marks
from divineos.core import work_item_doorman as doorman

# The door's three marks that say something about effort, in his words and not the station names. "his ask tied" is
# left out: everything this sheet lists is tied by definition.
_PLAIN_MARKS = (
    ("prior-art search", "looked first to see whether it already existed"),
    ("rough draft", "wrote the idea down first"),
    ("council walk", "thought it through with the council"),
)
# Stations the house has never recorded. They say "not recorded", never "missing" (Aether, 2026-12-14).
_NOT_RECORDED = ("tests ran", "ran live", "ran on both seats")
_COULD_NOT_READ = "The effort each ask received could not be read just now."


@dataclass(frozen=True)
class TiedWork:
    """One piece of work tied to one of his asks."""

    item_id: str
    how: str
    door_pass: str  # "passed", "none" or "unreadable": what the door itself recorded when it let the work through
    bypass: tuple[str, ...] | None  # None: the bypass record could not be read


def _scan() -> tuple[dict[int, list[tuple[str, str]]], int] | None:
    """Every tie to an ask on this seat as {ask number: [(item id, how)]}, and how many tie files could not be read.

    None when the folder itself cannot be listed. A tie file that exists but cannot be read is counted, never
    skipped silently and never allowed to hide the others. Ties to a correction (a different file) are not read.
    """
    root = marks.divineos_home() / "build_items"
    if not root.is_dir():
        return {}, 0
    ties: dict[int, list[tuple[str, str]]] = {}
    unreadable = 0
    try:
        folders = sorted(root.iterdir())
    except OSError:
        return None
    for folder in folders:
        tie = folder / "bound_request.json"
        if not tie.is_file():
            continue
        try:
            data = json.loads(tie.read_text(encoding="utf-8"))
            request_id = int(data["request_id"])
            how = str(data.get("how", ""))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            unreadable += 1
            continue
        ties.setdefault(request_id, []).append((folder.name, how))
    return ties, unreadable


def tied_count(request_id: int) -> int | None:
    """How many pieces of work are tied to this ask. None when the ties could not be read."""
    scanned = _scan()
    if scanned is None:
        return None
    return len(scanned[0].get(request_id, []))


def tied_work(request_id: int) -> list[TiedWork] | None:
    """The pieces of work tied to this ask, each with its marks and bypass record. None when unreadable."""
    scanned = _scan()
    if scanned is None:
        return None
    found = []
    for item_id, how in scanned[0].get(request_id, []):
        bypasses = doorman.bypasses_for(item_id)
        found.append(
            TiedWork(
                item_id=item_id,
                how=how,
                door_pass=marks.door_pass_of(item_id),
                bypass=None if bypasses is None else _bypass_lines(bypasses),
            )
        )
    return found


def _bypass_lines(rows: list[tuple[str, str]]) -> tuple[str, ...]:
    """One plain line per bypass: an emergency, one he was asked about first, or one with nothing of his stored."""
    lines = []
    for reason, his_words in rows:
        if reason.startswith(doorman.EMERGENCY_MARK):
            lines.append(
                "went through a bypass taken as an emergency, when he could not be reached"
            )
        elif his_words.strip():
            lines.append(
                "went through a bypass; I asked him first and his words are stored beside it"
            )
        else:
            lines.append("went through a bypass with none of his words stored")
    return tuple(lines)


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _render(request_ids: list[int]) -> list[str]:
    scanned = _scan()
    if scanned is None:
        return [_COULD_NOT_READ]
    lines = [
        "What each open ask has received so far. 'Found' means the house recorded it, "
        "not that it was done well; only his words say an ask landed."
    ]
    for request_id in request_ids:
        count = len(scanned[0].get(request_id, []))
        lines.append("")
        if not count:
            lines.append(f"  ask #{request_id}: no work has been tied to this ask")
        else:
            lines.append(
                f"  ask #{request_id}: {_plural(count, 'piece of work', 'pieces of work')} tied to this ask"
            )
        for work in tied_work(request_id) or []:
            lines.append(f"    - work {work.item_id}")
            if work.how:
                lines.append(f'        how, in my words: "{work.how}"')
            # What the DOOR recorded when it let this work through; the sheet never re-measures the marks itself
            # (the first version did, with the wrong clock, and accused work the door had accepted).
            if work.door_pass == "unreadable":
                lines.append("        the door's record of this work could not be read")
            else:
                said = "found" if work.door_pass == "passed" else "not recorded"
                for _station, plain in _PLAIN_MARKS:
                    lines.append(f"        {plain}: {said}")
            for thing in _NOT_RECORDED:
                lines.append(f"        {thing}: not recorded")
            if work.bypass is None:
                lines.append("        whether it went through a bypass could not be read")
            for line in work.bypass or ():
                lines.append(f"        {line}")
        lines.append("    he has not said it landed; only his words close an ask")
    if scanned[1]:
        lines.append("")
        lines.append(
            f"{_plural(scanned[1], 'tie', 'ties')} could not be read and "
            f"{'is' if scanned[1] == 1 else 'are'} not counted above."
        )
    return lines


def render(request_ids: list[int]) -> list[str]:
    """The sheet as printable lines, under his open asks. A failure here is one line, never a hidden ask."""
    try:
        return _render(request_ids)
    except Exception:  # noqa: BLE001 - a bug in the sheet must never take his asks off the screen
        # fail-soft: the asks print first from their own store; this says the effort part could not be read
        return [_COULD_NOT_READ]
