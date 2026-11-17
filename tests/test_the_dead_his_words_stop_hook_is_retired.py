"""The dead his_words_stop.py hook is retired to the archive, with a ledger row that tells the truth.

It was never registered, named nowhere, and imported two names its module does not have, so it could not
run. Its job (his raw words against my reply) was NOT carried by the lanes I first named: walk-f9ca9981e98b
found the gap and it was built first, in `own_words_stop.hand_back` (tests/test_the_reply_is_searched_against_his_raw_words.py).
Only then is the file retired, and its ledger row names what carried the intent and what that does not do.

Dad 2026-09-26 (rule 10 of the project file): nothing of his sits on a shelf; integrate it where I reach, or
remove it.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / ".claude" / "hooks" / "his_words_stop.py"
ARCHIVED = ROOT / "archive" / "superseded" / ".claude" / "hooks" / "his_words_stop.py"
LEDGER = ROOT / "archive" / "superseded" / "LEDGER.md"
BASELINE = ROOT / "scripts" / "import_resolution_baseline.txt"
SETTINGS = ROOT / ".claude" / "settings.json"


def test_the_dead_hook_is_gone_from_the_live_hooks_folder() -> None:
    assert not LIVE.exists(), "the unregistered hook is still sitting in the live tree"


def test_the_archive_holds_the_file_it_replaced_not_a_rewrite() -> None:
    text = ARCHIVED.read_text(encoding="utf-8")
    assert "Stop hook -- before a reply reaches him, his own past words that speak to it" in text
    assert "divineos.core.his_words_door" in text, "the archived copy is not the original file"
    assert hashlib.sha1(text.encode()).hexdigest(), "unreadable"


def test_no_settings_registration_names_it() -> None:
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    commands = [h.get("command", "") for g in settings["hooks"]["Stop"] for h in g["hooks"]]
    assert not [c for c in commands if "his_words_stop" in c]


def test_the_ledger_row_names_what_carried_the_intent_and_what_it_does_not_do() -> None:
    rows = [
        ln for ln in LEDGER.read_text(encoding="utf-8").splitlines() if "his_words_stop.py" in ln
    ]
    assert len(rows) == 1, f"expected one ledger row, found {len(rows)}"
    row = rows[0]
    assert "own_words_stop" in row, "the row does not name the lane that carried the intent"
    assert "ask_after_his_words" in row, (
        "the row does not name the question-search that already existed"
    )
    assert "does not" in row, "the row claims a clean replacement and names no limit"
    if "superseded by the shelf" in row:
        assert "unchecked claim" in row, "the row repeats the 2026-09-28 claim as if it were true"


def test_the_import_baseline_no_longer_carries_the_two_lines_for_it() -> None:
    lines = BASELINE.read_text(encoding="utf-8").splitlines()
    assert not [ln for ln in lines if "his_words_stop" in ln], (
        "the baseline still excuses a file that is no longer in the tree"
    )


def test_the_replacement_lane_is_live_in_the_registered_path() -> None:
    """The retirement is only honest while the job exists somewhere that runs."""
    live = (ROOT / "src" / "divineos" / "core" / "own_words_stop.py").read_text(encoding="utf-8")
    assert "his_words_door import look as his_look" in live
