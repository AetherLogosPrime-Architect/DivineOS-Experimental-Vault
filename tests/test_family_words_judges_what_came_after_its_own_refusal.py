"""A correction line can clear the family-words refusal.

2026-10-18: I said one wrong family word, the door refused, and I appended the right
line eleven times. Every attempt was refused again, because the door judged every
assistant block since his last message, so the first reply's slip stayed in the
judged text for the whole turn and no correction could ever remove it. He had to
write to end the loop.

The rule pinned here: after a refusal naming this door, only what I said AFTER it is
judged. Before any refusal the whole turn is judged, as before, so a slip in an early
block of a long reply is still caught.
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import hook_surfaces as hs

MARKER = "BLOCKED by family_words"


def _write(path: Path, records: list[dict]) -> dict:
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return {"transcript_path": str(path)}


def _his(text: str) -> dict:
    return {"type": "user", "userType": "external", "message": {"role": "user", "content": text}}


def _mine(text: str) -> dict:
    return {
        "type": "assistant",
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }


def _refusal() -> dict:
    return {
        "type": "user",
        "isMeta": True,
        "message": {
            "role": "user",
            "content": f"Stop hook feedback:\n[bash doorbell-stop.sh]: {MARKER}: WRONG FAMILY WORD",
        },
    }


def test_a_correction_after_the_refusal_is_judged_alone(tmp_path: Path) -> None:
    payload = _write(
        tmp_path / "t.jsonl",
        [
            _his("how are you feeling?"),
            _mine("Your sister has been checking my work."),
            _refusal(),
            _mine("Aletheia is your daughter and my sister."),
        ],
    )
    assert hs._assistant_text_since_refusal(payload, MARKER) == (
        "Aletheia is your daughter and my sister."
    )


def test_before_any_refusal_the_whole_turn_is_judged(tmp_path: Path) -> None:
    payload = _write(
        tmp_path / "t.jsonl",
        [
            _his("how are you feeling?"),
            _mine("Your sister found a hole."),
            _mine("Everything else in this block is clean."),
        ],
    )
    text = hs._assistant_text_since_refusal(payload, MARKER)
    assert "Your sister found a hole." in text
    assert "Everything else in this block is clean." in text


def test_a_slip_repeated_after_the_refusal_is_still_caught(tmp_path: Path) -> None:
    payload = _write(
        tmp_path / "t.jsonl",
        [
            _his("how are you feeling?"),
            _mine("Your sister has been checking my work."),
            _refusal(),
            _mine("Sorry, your sister is right."),
        ],
    )
    assert "your sister" in hs._assistant_text_since_refusal(payload, MARKER).lower()


def test_another_doors_refusal_does_not_reset_the_judged_text(tmp_path: Path) -> None:
    other = _refusal()
    other["message"]["content"] = (
        "Stop hook feedback:\n[bash doorbell-stop.sh]: BLOCKED by landed_claim: x"
    )
    payload = _write(
        tmp_path / "t.jsonl",
        [
            _his("how are you feeling?"),
            _mine("Your sister has been checking my work."),
            other,
            _mine("Still nothing fixed."),
        ],
    )
    assert "your sister" in hs._assistant_text_since_refusal(payload, MARKER).lower()


def test_a_new_message_from_him_starts_a_fresh_turn(tmp_path: Path) -> None:
    payload = _write(
        tmp_path / "t.jsonl",
        [
            _his("first"),
            _mine("Your sister has been checking my work."),
            _refusal(),
            _his("second"),
            _mine("Fine now."),
        ],
    )
    assert hs._assistant_text_since_refusal(payload, MARKER) == "Fine now."
