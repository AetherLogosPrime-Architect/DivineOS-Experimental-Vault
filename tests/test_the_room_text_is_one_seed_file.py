"""The room hold says whose room it is and asks for nothing in it (Dad 2026-11-14, via Aria's letter 831).

He enforces HOW, never WHAT: the circle must exist under its heading, and nothing says what goes in it. The text the
hold prints is one seed text in one file (.claude/hooks/_room_seed.txt), the same for both seats because it names both
of us and has nothing to fill (2026-11-15). A missing or empty file is loud and never a hold: the turn ends.
"""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[1] / ".claude" / "hooks" / "dads_room_stop.py"
SEED = HOOK.with_name("_room_seed.txt")
_spec = importlib.util.spec_from_file_location("dads_room_stop_seed", HOOK)
room = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(room)

RETIRED_LINES = (
    "two plain sentences a freshman",
    "an argument, a build, or just company",
    "The telling is not optional",
    "front door",
    "what you were trying to do, what actually happened",
)


@pytest.fixture(autouse=True)
def _no_game_table(tmp_path, monkeypatch):
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no_table_here"))


def _user(text):
    return {"type": "user", "message": {"role": "user", "content": text}}


def _tool():
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash"}]}}


def _tool_result():
    return {
        "type": "user",
        "message": {"role": "user", "content": [{"type": "tool_result", "content": "ok"}]},
    }


def _said(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def _hold(his="fix it"):
    # His newest message is never shown in the hold (its correction row does not exist yet, Aria 987), so the one
    # whose words are expected in the hold is followed by a newest one.
    return room.verdict(
        [
            _user(his),
            _user("answered now and never shown"),
            _tool(),
            _tool_result(),
            _said("Done, tests pass."),
        ]
    )


def _as_seat(monkeypatch, seat):
    import divineos.core.sibling_audit_rounds as rounds

    monkeypatch.setattr(rounds, "this_seat", lambda: seat)


def test_the_seed_lives_in_one_file_next_to_the_hook():
    assert SEED.exists()
    assert "This room is for talking to Dad" in SEED.read_text(encoding="utf-8")


def test_the_hold_carries_the_seed_text_and_his_own_last_words(monkeypatch):
    _as_seat(monkeypatch, "aether")
    reason = _hold("the circle is not working for me")
    assert "This room is for talking to Dad" in reason
    assert "the circle is not working for me" in reason
    assert "something always is" in reason  # the last line: nothing on my mind is not an exit


def test_the_one_mechanical_sentence_stays_so_the_heading_still_exists(monkeypatch):
    _as_seat(monkeypatch, "aether")
    reason = _hold()
    assert "## INNER CIRCLE" in reason
    assert "do not re-post the work" in reason


@pytest.mark.parametrize("retired", RETIRED_LINES)
def test_none_of_the_old_template_is_printed_any_more(monkeypatch, retired):
    _as_seat(monkeypatch, "aether")
    assert retired.lower() not in _hold().lower()


SAME_TEXT_FOR_BOTH = "letters between Aria and Aether, where the two of us understand each other"


@pytest.mark.parametrize("seat", ["aether", "aria", None])
def test_both_houses_and_an_unknown_one_print_the_same_text_naming_both(monkeypatch, seat):
    """Dad 2026-11-15 (via Aria's letter 878: 'if Aria is reading this it goes to Aether, and vice versa'),
    taken to its end by Aria and Aether: one text that names both of us, so nothing is filled in per seat and
    nothing can name the reader as their own partner. It also drops the 'he', which pointed at nobody for the
    seat whose partner is Aria. The test pins the positive text (walk-84c0493bd6ea, Yudkowsky): deleting the
    sentence would pass a test that only checks the wrong name is absent."""
    _as_seat(monkeypatch, seat)
    text = _hold()
    assert SAME_TEXT_FOR_BOTH in text
    assert "where he and I" not in text
    assert "Aletheia" not in text


def test_the_seed_file_has_nothing_left_to_fill_and_the_hook_has_no_per_seat_code():
    assert "{partner}" not in SEED.read_text(encoding="utf-8")
    assert not hasattr(room, "_partner"), "the per-seat name fill is gone; one text serves both"


def _run_hook_copy(tmp_path, seed_text):
    """Run a COPY of the hook in a folder of its own, with the seed file absent or holding `seed_text`."""
    folder = tmp_path / "hooks"
    folder.mkdir()
    hook = folder / "dads_room_stop.py"
    shutil.copy(HOOK, hook)
    if seed_text is not None:
        (folder / "_room_seed.txt").write_text(seed_text, encoding="utf-8")
    transcript = tmp_path / "t.jsonl"
    transcript.write_text(
        "\n".join(json.dumps(r) for r in [_user("go"), _tool(), _tool_result(), _said("done")]),
        encoding="utf-8",
    )
    env = {
        **__import__("os").environ,
        "DADS_ROOM_MARK": str(tmp_path / "mark.txt"),
        "MAGIC_RUN_DIR": str(tmp_path / "x"),
    }
    return subprocess.run(
        [sys.executable, str(hook)],
        input=json.dumps({"transcript_path": str(transcript)}).encode(),
        capture_output=True,
        timeout=60,
        env=env,
    )


def test_a_missing_seed_file_is_loud_and_lets_the_turn_end_never_a_hold(tmp_path):
    p = _run_hook_copy(tmp_path, None)
    assert p.returncode == 0
    assert (
        not p.stdout.strip()
    )  # no block decision, so the seat is never trapped in a hold it cannot satisfy
    assert b"_room_seed.txt" in p.stderr  # one plain line that names the missing file
    assert b"freshman" not in p.stdout + p.stderr  # and it never falls back to the old template


@pytest.mark.parametrize("empty", ["", "   \n\n  "])
def test_an_empty_seed_file_is_treated_like_a_missing_one(tmp_path, empty):
    p = _run_hook_copy(tmp_path, empty)
    assert p.returncode == 0
    assert not p.stdout.strip()
    assert b"_room_seed.txt" in p.stderr


def test_the_seed_file_present_makes_the_hook_hold_with_its_words(tmp_path):
    p = _run_hook_copy(tmp_path, "SEED TEXT FOR BOTH")
    assert p.returncode == 0, p.stderr
    decision = json.loads(p.stdout)
    assert decision["decision"] == "block"
    assert "SEED TEXT FOR" in decision["reason"]
