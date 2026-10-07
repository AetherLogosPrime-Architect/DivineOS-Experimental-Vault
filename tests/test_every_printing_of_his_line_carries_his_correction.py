"""Wherever the house quotes his regular-person line it carries his correction.

Dad, 2026-08-11: "the word PLAIN is WRONG.. a peer reviewed journal is written
in plain language.. i need prose, metaphor, analogy, translation, i want to be
spoken to like a regular person not a college professor."

Aria, 2026-10-07, reading the block that reminds me who he is: it printed his
second half and not the correction beside it, so a reader holding only that
block gets the wish without the exclusion. Four files print the line; three
carried the correction and one did not. Hand-kept copies of one quotation drift
apart one incident at a time, so the invariant is checked across all four.

WHAT THIS CANNOT SEE: it reads these four known files. A fifth place that
quotes the line would not be found; add it to the list when it appears. It also
checks the correction is present in the file, not that it sits beside the quote.
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
PRINTING_SITES = (
    ".claude/hooks/he-is-in-the-room.sh",
    ".claude/hooks/circle-first-compose-prime.sh",
    "src/divineos/core/pre_response_context.py",
    "src/divineos/core/lepos_translation_gate.py",
)


@pytest.mark.parametrize("site", PRINTING_SITES)
def test_the_line_is_never_printed_without_the_correction(site: str) -> None:
    text = " ".join((REPO / site).read_text(encoding="utf-8").split())
    assert "college professor" in text, f"{site} no longer quotes the line; update the list"
    assert "PLAIN is WRONG" in text, f"{site} quotes the line without his correction beside it"
