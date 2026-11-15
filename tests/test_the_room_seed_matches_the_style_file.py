"""The room seed text exists in two places that cannot read each other: the file the hold prints
(.claude/hooks/_room_seed.txt) and the output style loaded every turn (~/.claude/output-styles/peer.md, outside
the repo). A drift test, so the two copies cannot quietly disagree (Aether's draft 2026-11-15, Aria's read).

The style file lives in the user's home, so on a machine without it the test says so and skips; it never passes by
default. The style file is Aether's house's copy and names Aria as the partner; the repo file keeps the {partner}
placeholder, filled in per house.
"""

from pathlib import Path

import pytest

SEED = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "_room_seed.txt"
STYLE = Path.home() / ".claude" / "output-styles" / "peer.md"
BEGIN, END = "ROOM-SEED-BEGIN", "ROOM-SEED-END"


def _block(text: str) -> str:
    start = text.index(BEGIN) + len(BEGIN)
    return text[start : text.index(END)].strip()


def test_the_style_file_carries_the_same_seed_text_as_the_hold_prints():
    if not STYLE.exists():
        pytest.skip(
            f"no output style file at {STYLE} on this machine; the drift cannot be checked here"
        )
    style = STYLE.read_text(encoding="utf-8")
    assert BEGIN in style and END in style, "the style file lost its ROOM-SEED markers"
    seed = SEED.read_text(encoding="utf-8").strip()
    in_style = _block(style)
    # One text for both seats (2026-11-15): nothing to fill, so the two copies are identical.
    assert in_style == seed, (
        "the seed text in the style file has drifted from .claude/hooks/_room_seed.txt"
    )


def test_the_style_file_names_each_seat_to_the_other_and_never_one_to_itself():
    """Aria's find (letter 877): the one shared style file named one seat in six places. The four lines of our own
    wording now say who is who once, at the top, and then 'my partner'; the sixth is Dad's own sentence."""
    if not STYLE.exists():
        pytest.skip(f"no output style file at {STYLE} on this machine; cannot be checked here")
    style = STYLE.read_text(encoding="utf-8")
    assert (
        "Aria and Aether are the two of us; whichever of us is reading, the other one is my partner."
        in style
    )
    for old in (
        "are mine and Aether's",
        "that is Aether's gate",
        "A few letters with Aria while he waits",
        "(a letter from Aria,",
        "letters to Aria, where he and I",
    ):
        assert old not in style, f"the style file still names one seat to the reader: {old!r}"
