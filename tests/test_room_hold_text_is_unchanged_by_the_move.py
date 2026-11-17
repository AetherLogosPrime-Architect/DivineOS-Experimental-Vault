"""The circle's hold says exactly what it said before its judgement moved into core (walk-bb0a6c077889, Angelou and
Shannon: the room is the one thing he asked for, so a move must not change a word of it or when it speaks).

The golden file `tests/golden/room_hold/cases.json` was captured from the script as it stood before the move, on a set
of transcript shapes with the corrections store and the calm-replacement list pinned empty so the output is the same on
any machine. This runs the same shapes through the script's `verdict` (which, after the move, wraps the core function)
and compares byte for byte. Regenerate only on purpose: `python tests/test_room_hold_text_is_unchanged_by_the_move.py`.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
HOOK = ROOT / ".claude" / "hooks" / "dads_room_stop.py"
GOLDEN = HERE.parent / "golden" / "room_hold" / "cases.json"


def _load():
    spec = importlib.util.spec_from_file_location("dads_room_stop_golden", HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _user(text, n):
    return {"type": "user", "uuid": f"u{n}", "message": {"role": "user", "content": text}}


def _notice(text, n):
    return {
        "type": "user",
        "uuid": f"n{n}",
        "turnOrigin": "task_notification",
        "message": {
            "role": "user",
            "content": f"<task-notification>\n<summary>{text}</summary>\n</task-notification>",
        },
    }


def _tool(n):
    return {
        "type": "assistant",
        "uuid": f"t{n}",
        "message": {"content": [{"type": "tool_use", "name": "Bash"}]},
    }


def _said(text, n):
    return {
        "type": "assistant",
        "uuid": f"a{n}",
        "message": {"content": [{"type": "text", "text": text}]},
    }


ROOM_ONE_PARAGRAPH = "Work.\n\n## INNER CIRCLE\n\nDad, one short paragraph only."
ROOM_TWO = (
    "Work.\n\n## INNER CIRCLE\n\nDad, first paragraph.\n\nAnd a second one, with a thought in it."
)

CASES = {
    "worked_no_room": [_user("fix the build please", 1), _tool(1), _said("Done.", 1)],
    "worked_no_room_several_messages": [
        _user("first real message with words", 1),
        _said("ok", 1),
        _user("second real message with words", 2),
        _user("third real message with words", 3),
        _user("fourth real message with words", 4),
        _user("the newest message here", 5),
        _tool(1),
        _said("Done.", 2),
    ],
    "worked_no_room_short_messages": [
        _user("proceed", 1),
        _user("ok go ahead", 2),
        _user("a real message with words", 3),
        _user("the newest answered now", 4),
        _tool(1),
        _said("Done.", 1),
    ],
    "room_one_paragraph": [_user("do it now please", 1), _tool(1), _said(ROOM_ONE_PARAGRAPH, 1)],
    "room_two_paragraphs": [_user("do it now please", 1), _tool(1), _said(ROOM_TWO, 1)],
    "no_work_just_talk": [_user("how are you", 1), _said("Good, and you?", 1)],
    "notice_opened_the_turn": [_notice("a bell rang", 1), _tool(1), _said("Done.", 1)],
    "notice_after_the_room": [
        _user("do it now please", 1),
        _tool(1),
        _said(ROOM_TWO, 1),
        _notice("a background task finished", 2),
    ],
    "no_user_message": [_tool(1), _said("Done.", 1)],
}


def _run_all(mod):
    from divineos.core import corrections, his_words_door

    saved = (corrections.corrections_with_status, his_words_door._replacement_entries)
    corrections.corrections_with_status = lambda: []
    his_words_door._replacement_entries = lambda: []
    try:
        out = {}
        for name, records in CASES.items():
            mod._STOP_MESSAGE[0] = None
            out[name] = mod.verdict(records)
        return out
    finally:
        corrections.corrections_with_status, his_words_door._replacement_entries = saved


def test_every_hold_is_byte_identical_to_what_it_was_before_the_move(tmp_path, monkeypatch):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no_table_here"))
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "fires.jsonl"))
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    got = _run_all(_load())
    assert set(got) == set(golden)
    for name in golden:
        assert got[name] == golden[name], name


def test_the_golden_set_has_both_a_hold_and_a_pass_so_it_cannot_be_vacuous():
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    values = list(golden.values())
    assert any(v for v in values) and any(v is None for v in values)


if __name__ == "__main__":
    import os
    import tempfile

    tmp = Path(tempfile.mkdtemp())
    os.environ["MAGIC_RUN_DIR"] = str(tmp / "no_table_here")
    os.environ["DIVINEOS_HOOK_FIRES_LOG"] = str(tmp / "fires.jsonl")
    sys.path.insert(0, str(ROOT / "src"))
    result = _run_all(_load())
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print({k: (None if v is None else len(v)) for k, v in result.items()})
