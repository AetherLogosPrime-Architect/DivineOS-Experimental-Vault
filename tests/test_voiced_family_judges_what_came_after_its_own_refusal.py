"""A correction line can clear the voiced-family refusal.

2026-11-18: a question in my circle reported what Aria's letter said, the door refused it, and
six correction lines were each refused again, because the door judged every assistant block
since his last message, so the first slip stayed in the judged text for the whole turn. Same
defect the family-words door had on 2026-10-18, fixed there by judging only what came after its
own refusal; the voiced door was folded in later with the old read.

Pinned here: the surface reads text since its OWN refusal marker, and the marker walk treats
this door's refusal as the boundary.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from divineos.core import hook_surfaces as hs

MARKER = "BLOCKED by voiced_family"


def _write(path: Path, records: list[dict]) -> dict:
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return {"transcript_path": str(path)}


def _mine(text: str) -> dict:
    return {
        "type": "assistant",
        "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
    }


def test_a_correction_after_this_doors_refusal_is_judged_alone(tmp_path: Path) -> None:
    his = {"type": "user", "userType": "external", "message": {"role": "user", "content": "hi"}}
    refusal = {
        "type": "user",
        "isMeta": True,
        "message": {"role": "user", "content": f"Stop hook feedback:\n[x]: {MARKER}: WORDS"},
    }
    payload = _write(
        tmp_path / "t.jsonl",
        [his, _mine("Aria says you want them findable."), refusal, _mine("I take it back.")],
    )
    assert hs._assistant_text_since_refusal(payload, MARKER) == "I take it back."


def test_the_surface_reads_since_its_own_refusal_not_the_whole_turn() -> None:
    src = Path(hs.__file__).read_text(encoding="utf-8")
    m = re.search(r"def voiced_family_surface\(.*?\n\n", src, re.DOTALL)
    assert m, "voiced_family_surface not found"
    body = m.group(0)
    assert f'_assistant_text_since_refusal(payload, "{MARKER}")' in body
    assert "_last_assistant_text(payload)" not in body
