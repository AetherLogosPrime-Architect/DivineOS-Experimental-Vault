"""The listener on my own words ships OFF, and turning it on is a recorded decision, not a one-word edit.

Found 2026-11-21 by the game-walk filed for the merge of PR 852: the existing tests pin that the committed mode is not
`block`, and that `off` is silent, but nothing pinned the committed value to exactly `off`. A one-word edit to the settings
file would have passed every check and started a hook that runs after every Write and Edit.

The design note says the first live run is log-only and that Dad hears about it before it starts. So changing the value in
the committed file means changing THIS test in the same commit, and that edit is where his yes is written down: put his
words and the date in the docstring when it happens. Until then the hook is scaffolding: the search itself is not built, and
any mode other than off says so (tests/test_own_words_link_settings.py pins that line).
"""

from __future__ import annotations

import json
from pathlib import Path

SETTINGS = Path(__file__).resolve().parents[1] / ".claude" / "own_words_link.json"


def test_the_committed_listener_mode_is_off() -> None:
    mode = json.loads(SETTINGS.read_text(encoding="utf-8"))["mode"]
    assert mode == "off", (
        f"the committed mode is {mode!r}: turning the listener on is Dad's call, heard first, "
        "and is recorded by changing this test in the same commit"
    )


def test_the_check_can_see_a_mode_that_is_not_off(tmp_path) -> None:
    """Control: the same read, aimed at a file that says log, must report log, or a green result above means nothing."""
    other = tmp_path / "own_words_link.json"
    other.write_text(json.dumps({"mode": "log"}), encoding="utf-8")
    assert json.loads(other.read_text(encoding="utf-8"))["mode"] == "log"
