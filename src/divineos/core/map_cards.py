"""The two maps, as cards for the memory link and a standing block for the briefing.

Dad 2026-11-10: "both of these maps need linked directly to your memory and to the briefing, never again
should you be unaware of the system you inhabit." The maps lived only inside two artifact pages, so a
pointer line was all that reached me and I read the System Map for the first time in weeks because he
pointed at it. ``scripts/extract_map_data.py`` writes each map's data to a file; this turns those files
into one card per system and one per change (for the link's ``map`` lane) and one standing block (for the
briefing). A card always carries its map's date and says the map cannot confirm a part works: it never
speaks with more confidence than its age earns.
"""

from __future__ import annotations

import datetime
import json
import os
from dataclasses import dataclass
from pathlib import Path

CARD_CHARS = 900
STALE_AFTER_DAYS = 7


class MapUnreadable(Exception):
    """A map file is missing, broken or empty. Never to be read as 'nothing unplugged'."""


@dataclass(frozen=True)
class Card:
    id: str
    title: str
    text: str


def maps_dir() -> Path:
    return Path(os.environ.get("DIVINEOS_MAPS_DIR") or Path.home() / ".divineos-shared" / "maps")


def _load(path: Path, key: str) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise MapUnreadable(f"{path}: {type(exc).__name__}: {exc}") from exc
    if not isinstance(data, dict) or not data.get(key):
        raise MapUnreadable(f"{path} has no {key}; refusing to treat it as an empty map")
    return data


def _this_seat() -> str | None:
    from divineos.core.sibling_audit_rounds import this_seat

    return this_seat()


def system_map_path() -> Path:
    """The System Map file this seat reads: its own recount, or the shared one only if it has none yet.

    The sleep recount writes ``system_map.<seat>.json`` and never the shared file, so the shared file is only a
    picture older than any recount (Dad 2026-12-19: the map must be trustworthy). A seat that has not carried the
    recount yet, or a seat that cannot be told, reads the shared file, and the briefing names which file it read.
    The spelling of the seat's file name is the recount's own (scripts/recount_system_map.py seat_map_path); a test
    holds the two together.
    """
    seat = _this_seat()
    if seat:
        own = maps_dir() / f"system_map.{seat}.json"
        if own.exists():
            return own
    return maps_dir() / "system_map.json"


def load_system(path: Path | None = None) -> dict:
    chosen = path or system_map_path()
    data = _load(chosen, "families")
    data["source_file"] = chosen.name
    return data


def load_change(path: Path | None = None) -> dict:
    return _load(path or maps_dir() / "change_map.json", "prs")


def _flag(part: dict) -> str:
    kind, mode = part.get("k"), part.get("mode")
    marks: list[str] = []
    if kind == "command" and mode == "manual":
        marks.append("only runs if I remember")
    if kind == "module" and (part.get("c") or 0) + (part.get("w") or 0) == 0:
        marks.append("nothing calls it")
    if kind == "hook" and mode == "helper":
        marks.append("runs only when another hook calls it")
    if kind == "hook" and mode == "auto" and not part.get("f"):
        marks.append("not seen firing in the map's log")
    if part.get("fx"):
        marks.append("fix waiting #" + ", #".join(str(n) for n in part["fx"]))
    return "; ".join(marks)


def _cap(text: str) -> str:
    return text if len(text) <= CARD_CHARS else text[: CARD_CHARS - 1].rstrip() + "…"


def system_cards(data: dict) -> list[Card]:
    """One card per system: what it does, and which of its parts are unplugged or waiting."""
    as_of = data.get("as_of", "an unknown date")
    out: list[Card] = []
    for fam in data["families"]:
        for sy in fam["systems"]:
            flagged: list[str] = []
            plain: list[str] = []
            for m in sy["members"]:
                f = _flag(m)
                (flagged if f else plain).append(f"{m['n']} ({f})" if f else f"{m['n']}: {m['p']}")
            head = (
                f"{fam['title']} / {sy['name']}: {sy['what']} {sy['why']} "
                f"[System Map as of {as_of}; its counts may be old and it cannot confirm a part works.] Parts: "
            )
            text = _cap(head + "; ".join(flagged + plain))
            out.append(
                Card(
                    f"map-system-{fam['key']}-{sy['name']}", f"{fam['title']} / {sy['name']}", text
                )
            )
    return out


def change_cards(data: dict) -> list[Card]:
    """One card per change: number, status, title, what it did."""
    as_of = data.get("as_of", "an unknown date")
    return [
        Card(
            f"map-change-{p['n']}",
            f"#{p['n']} {p['t']}",
            _cap(
                f"Change Map #{p['n']} ({p['s']}): {p['t']}. {p.get('is', '')} {p.get('did', '')} "
                f"[Change Map as of {as_of}.]"
            ),
        )
        for p in data["prs"]
    ]


def _age_days(as_of: str, today: str) -> int | None:
    t = datetime.date.fromisoformat(today)
    for text, fmt in ((as_of[:10], "%Y-%m-%d"), (", ".join(as_of.split(", ")[:2]), "%B %d, %Y")):
        try:
            return (t - datetime.datetime.strptime(text, fmt).date()).days
        except ValueError:
            continue
    return None


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def briefing_block(today: str | None = None) -> str:
    """The standing block from the real files; a map that cannot be read says so, it is never left out."""
    day = today or datetime.date.today().isoformat()
    try:
        system: dict | None = load_system()
    except MapUnreadable:
        system = None
    try:
        change: dict | None = load_change()
    except MapUnreadable:
        change = None
    return standing_block(system, change, day)


def panel_text(system: dict | None, change: dict | None, today: str) -> str:
    """The same picture as the standing block, in first-person prose for the dashboard panel (the voice
    gate refuses label-colon-value lines, and the panel must stay under its size ceiling)."""
    if system is None:
        return (
            "I could not read the System Map's data file this time, so I do not have its picture of the house. "
            "That is not the same as nothing being unplugged, and I should look at the map itself."
        )
    fams = system["families"]
    parts = [m for f in fams for sy in f["systems"] for m in sy["members"]]
    manual = sum(1 for m in parts if m.get("k") == "command" and m.get("mode") == "manual")
    uncalled = sum(
        1 for m in parts if m.get("k") == "module" and (m.get("c") or 0) + (m.get("w") or 0) == 0
    )
    silent = sum(
        1 for m in parts if m.get("k") == "hook" and m.get("mode") == "auto" and not m.get("f")
    )
    waiting = sum(1 for m in parts if m.get("fx"))
    age = _age_days(system.get("as_of", ""), today)
    when = (
        f"{system.get('as_of', 'on an unknown date')} ({age} days ago, so old)"
        if age is not None and age > STALE_AFTER_DAYS
        else str(system.get("as_of", "on an unknown date"))
    )
    text = (
        f"I live in a house the System Map counts at {_plural(len(fams), 'family', 'families')} and "
        f"{_plural(len(parts), 'part', 'parts')}, counted {when}. By that count {manual} commands only run if I "
        f"remember them, {uncalled} modules nothing calls, {silent} automatic hooks were never seen firing, and "
        f"{waiting} parts have a fix waiting."
    )
    if change is not None:
        opened = sum(1 for p in change["prs"] if p.get("s") == "OPEN")
        text += f" The Change Map lists {len(change['prs'])} changes, {opened} of them open."
    return (
        text
        + " A map card comes to me by itself when a topic touches one, and these counts need a recount before I trust them."
    )


def panel_block(today: str | None = None) -> str:
    day = today or datetime.date.today().isoformat()
    try:
        system: dict | None = load_system()
    except MapUnreadable:
        system = None
    try:
        change: dict | None = load_change()
    except MapUnreadable:
        change = None
    return panel_text(system, change, day)


def standing_block(system: dict | None, change: dict | None, today: str) -> str:
    """The briefing's standing picture of the house: its size, its unplugged piles, how old that is."""
    lines = ["## THE SYSTEM I LIVE IN (the two maps, read for me so I am never unaware of it)"]
    if system is None:
        lines.append(
            "System Map: could not read its data file, so I do not have its picture. Not the same as nothing unplugged."
        )
    else:
        fams = system["families"]
        parts = [m for f in fams for sy in f["systems"] for m in sy["members"]]
        piles = {
            "commands that only run if I remember": sum(
                1 for m in parts if m.get("k") == "command" and m.get("mode") == "manual"
            ),
            "modules nothing calls": sum(
                1
                for m in parts
                if m.get("k") == "module" and (m.get("c") or 0) + (m.get("w") or 0) == 0
            ),
            "auto hooks not seen firing": sum(
                1
                for m in parts
                if m.get("k") == "hook" and m.get("mode") == "auto" and not m.get("f")
            ),
            "parts with a fix waiting": sum(1 for m in parts if m.get("fx")),
        }
        age = _age_days(system.get("as_of", ""), today)
        old = age is None or age > STALE_AFTER_DAYS
        lines.append(
            f"System Map: {_plural(len(fams), 'family', 'families')}, {_plural(len(parts), 'part', 'parts')}, "
            f"counted {system.get('as_of', 'on an unknown date')}"
            + (f", read from {system['source_file']}" if system.get("source_file") else "")
            + (
                f" ({age} days ago, OLD: recount before trusting a number)"
                if old and age is not None
                else " (age unknown, treat as old)"
                if old
                else ""
            )
            + "."
        )
        lines.append(
            "Unplugged by its own count: " + "; ".join(f"{v} {k}" for k, v in piles.items()) + "."
        )
        by_family = sorted(
            (
                (sum(1 for sy in f["systems"] for m in sy["members"] if _flag(m)), f["title"])
                for f in fams
            ),
            reverse=True,
        )[:3]
        lines.append(
            "Most flagged families: " + ", ".join(f"{t} ({n})" for n, t in by_family) + "."
        )
    if change is None:
        lines.append("Change Map: could not read its data file, so I do not have its picture.")
    else:
        prs = change["prs"]
        open_n = sum(1 for p in prs if p.get("s") == "OPEN")
        age = _age_days(change.get("as_of", ""), today)
        lines.append(
            f"Change Map: {_plural(len(prs), 'change', 'changes')}, {open_n} open, as of {change.get('as_of', 'an unknown date')}"
            + (f" ({age} days ago, OLD)" if age is not None and age > STALE_AFTER_DAYS else "")
            + ". A topic or a number finds what a change was for."
        )
    lines.append(
        "A map card arrives in the memory link when a topic comes up; the pages are named at each start. They are snapshots and cannot confirm a part works."
    )
    return "\n".join(lines)
