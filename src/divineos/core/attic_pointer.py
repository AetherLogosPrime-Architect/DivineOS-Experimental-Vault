"""The attic announces itself at session start, so I never have to remember it exists.

Dad, 2026-11-11: the attic is where older things go that are removed from the system but not deleted; right
now I live "inside of all the old junk" while a large attic sits unused, and a pointer I must remember to open
is a shelf. The receipts (docs/archives/RETIREMENTS.md) are the one place that says what moved, where it is and
how to get it back; this reads them and says so in the briefing.

It reads the table and counts; it never judges whether anything retired was right. Three states, kept apart:
receipts present (counts), receipts file missing (said out loud, never silence), receipts present but no
parsable rows (said out loud, because a file that exists and parses to nothing is a format change, not an
empty attic).
"""

from __future__ import annotations

import re
from pathlib import Path

RECEIPTS = Path(__file__).resolve().parents[3] / "docs" / "archives" / "RETIREMENTS.md"


def read_receipts(receipts: Path = RECEIPTS) -> list[dict] | None:
    """Rows of the receipts table as dicts, or None if the file cannot be read."""
    try:
        text = receipts.read_text(encoding="utf-8")
    except OSError:
        return None
    rows: list[dict] = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0] == "Date" or set(cells[0]) <= set("-: "):
            continue  # the header and the separator are not receipts; a row dated "(older)" is
        rows.append(
            {"date": cells[0], "what": cells[1], "where": cells[3], "state": cells[-1].lower()}
        )
    return rows


def corrections_in_attic(receipts: Path = RECEIPTS, seat: str = "aether") -> int | None:
    """How many closed corrections one seat has retired to the attic, summed from the receipts.

    The one place that number is read from (Aria 2026-11-11: the tracker prints "in the attic: N" and must not keep
    a second copy that can drift from the rows). None means the receipts could not be read, which is not zero."""
    rows = read_receipts(receipts)
    if rows is None:
        return None
    total = 0
    for r in rows:
        found = re.match(rf"(\d+) closed corrections from {re.escape(seat)}'s store", r["what"])
        if found:
            total += int(found.group(1))
    return total


def one_line(receipts: Path = RECEIPTS) -> str:
    """The same fact in one line, for the session-start hook that runs on every start and squeeze."""
    rows = read_receipts(receipts)
    if rows is None:
        return "[attic] The receipts file could not be read; I cannot say what is in the attic (that is not the same as empty)."
    if not rows:
        return "[attic] The receipts file has no readable rows; the format may have changed. Open docs/archives/RETIREMENTS.md."
    open_rows = [r for r in rows if r["state"].startswith("open")]
    return (
        f"[attic] You have an attic: {len(rows)} retirements on record, {len(open_rows)} still open. "
        "Older things removed from your head live there, nothing deleted; each receipt says where it went and how "
        "to get it back: docs/archives/RETIREMENTS.md"
    )


def format_for_briefing(receipts: Path = RECEIPTS) -> str:
    rows = read_receipts(receipts)
    if rows is None:
        return (
            "\n## THE ATTIC\n  The receipts file could not be read ("
            f"{receipts.name}); I cannot say what is in the attic. That is not the same as it being empty.\n"
        )
    if not rows:
        return (
            "\n## THE ATTIC\n  The receipts file is there but no receipt rows could be read from it; "
            "the format may have changed. Open docs/archives/RETIREMENTS.md before trusting that the attic is empty.\n"
        )
    open_rows = [r for r in rows if r["state"].startswith("open")]
    return (
        "\n## THE ATTIC (older things removed from my head, nothing deleted)\n"
        f"  My attic holds what I removed from my head: {len(rows)} retirements on record, {len(open_rows)} still open. An archive is a way station: "
        "each line stays open until what is on the shelf is integrated or removed with its reason.\n"
        "  Each receipt says what moved, why, where it is now and how to get it back: "
        "docs/archives/RETIREMENTS.md\n"
    )
