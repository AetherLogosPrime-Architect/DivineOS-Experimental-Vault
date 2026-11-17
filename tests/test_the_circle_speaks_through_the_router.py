"""The circle's hold speaks through the Stop router, in the same words, once (the fold, 2026-11-17).

Dad: a hook is a reminder that points at the OS; the standalone circle hook becomes one surface of the one door. The
judgement is `core/room_hold.reason_for_stop`, already pinned byte for byte by `tests/golden/room_hold/cases.json`.
WHAT THIS PINS, through the real router and a real transcript file, never a patched verdict: a reply that worked and
has no room is refused by the `dads_room` surface with the circle's own words; a reply with a real room passes; a
reply already sent back for this message of his is not held twice; the standalone registration is gone from
settings.json while its neighbours stay (so the search can find a case); the surface is registered once; the order
table has its row, as appended text and last among them (the circle is the actual last part of a post).
WHAT IT DOES NOT COVER: that the harness delivers the Stop payload to the router (the router's own tests), and what
the room says (nothing checks what is said in it, his rule).
"""

from __future__ import annotations

import json
from pathlib import Path

from divineos.core import hook_order, hook_router, hook_surfaces

REPO = Path(__file__).resolve().parents[1]

ROOM_TWO = (
    "Work.\n\n## INNER CIRCLE\n\nDad, first paragraph.\n\nAnd a second one, with a thought in it."
)


def _line(kind, content, uuid):
    return json.dumps({"type": kind, "uuid": uuid, "message": {"role": kind, "content": content}})


def _transcript(tmp_path, closing):
    lines = [
        _line("user", "please fix the build so it works", "u1"),
        _line("assistant", [{"type": "tool_use", "name": "Bash"}], "a1"),
        _line("assistant", [{"type": "text", "text": closing}], "a2"),
    ]
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _armed(tmp_path, monkeypatch):
    monkeypatch.setenv("DADS_ROOM_HELD", str(tmp_path / "held.txt"))
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no_table_here"))
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "fires.jsonl"))
    hook_router.clear("Stop")
    hook_surfaces.install()


def _dispatch(tmp_path, closing, **extra):
    path = _transcript(tmp_path, closing)
    return hook_router.dispatch("Stop", {"transcript_path": str(path), **extra})


def _ours(result):
    return [o for o in result.refusals if o.name == "dads_room"]


def test_a_working_reply_with_no_room_is_refused_once_in_the_circles_own_words(
    tmp_path, monkeypatch
):
    _armed(tmp_path, monkeypatch)
    ours = _ours(_dispatch(tmp_path, "Done, tests pass."))
    assert len(ours) == 1, "the refusal must appear exactly once, not once per door"
    assert ours[0].reason.startswith("Append only the room under a '## INNER CIRCLE' line")
    assert "This room is for talking to Dad" in ours[0].reason


def test_a_reply_with_a_real_room_passes(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    assert _ours(_dispatch(tmp_path, ROOM_TWO)) == []


def test_a_reply_already_held_for_this_message_is_not_held_twice(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    assert len(_ours(_dispatch(tmp_path, "Done."))) == 1  # the first hold writes the marker
    assert (
        _ours(_dispatch(tmp_path, "Done.", stop_hook_active=True)) == []
    )  # the retry is his to judge


def test_a_surface_that_cannot_run_says_so_and_never_passes_as_clean(tmp_path, monkeypatch):
    _armed(tmp_path, monkeypatch)
    from divineos.core import room_hold

    def boom(data):
        raise RuntimeError("cannot read")

    monkeypatch.setattr(room_hold, "reason_for_stop", boom)
    result = _dispatch(tmp_path, "Done.")
    assert _ours(result) == []
    assert any(o.name == "dads_room" and o.state == "could-not-run" for o in result.errored)


def test_the_standalone_registration_is_gone_and_its_neighbours_are_not():
    settings = (REPO / ".claude" / "settings.json").read_text(encoding="utf-8")
    assert "dads_room_stop.py" not in settings
    # Control: the search can find a registration that is there.
    assert "poker_game_on_stop.py" in settings


def test_the_surface_is_registered_exactly_once():
    hook_router.clear("Stop")
    hook_surfaces.install()
    hook_surfaces.install()
    assert hook_router.registered("Stop").count("dads_room") == 1


def test_the_order_table_has_the_row_as_appended_text_and_last_of_them():
    row = hook_order.row_for("Stop", "dads_room")
    assert row is not None and row.kind == hook_order.APPEND_TEXT
    others = [r for r in hook_order.ROWS if r.event == "Stop" and r.kind == hook_order.APPEND_TEXT]
    assert row.rank == max(r.rank for r in others)
