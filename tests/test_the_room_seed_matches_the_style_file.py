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
    # Either house's copy is valid: the partner's name is the only part that may differ.
    assert any(in_style == seed.replace("{partner}", name) for name in ("Aria", "Aether")), (
        "the seed text in the style file has drifted from .claude/hooks/_room_seed.txt"
    )
