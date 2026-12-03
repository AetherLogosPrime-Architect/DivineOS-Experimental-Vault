"""A chess game is a live game, and the briefing check does not freeze it (Dad, 2026-12-02: fix the freeze first).

At the chess table `require_briefing` stopped my next tool call after 200 tool uses, and a chess move is about three of
them. Two faults, found by reading the code: the house's "is a game live" fact has never heard of chess, and the window
counts a table call like a work call. Every test has a control, so a pass means the check can see both cases.
Draft: docs/drafts/the_briefing_check_stops_freezing_a_live_game_draft_2026-12-02.md"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from divineos.core import his_voice_is_at_a_table as at_table
from divineos.core import hook_surfaces as hs
from divineos.core import play_side

TABLE_CALL = {
    "tool_name": "PowerShell",
    "tool_input": {"command": r"python C:\chess-play\wait_turn.py aether 580"},
}
WORK_CALL = {"tool_name": "Edit", "tool_input": {"file_path": "x.py"}}


def _serve(view: dict):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            body = json.dumps(view).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


@pytest.fixture
def only_chess_can_say_yes(tmp_path, monkeypatch):
    """No Magic table, and the poker address points at nothing, so only the chess answer can make a table live."""
    monkeypatch.setenv("MAGIC_RUN_DIR", str(tmp_path / "no-magic-here"))
    monkeypatch.setenv("POKER_TABLE_URL", "http://127.0.0.1:9")


def _chess(monkeypatch, view):
    server = _serve(view)
    monkeypatch.setenv("CHESS_TABLE_URL", f"http://127.0.0.1:{server.server_port}")
    return server


def test_a_game_being_played_at_the_chess_table_is_a_live_game(only_chess_can_say_yes, monkeypatch):
    server = _chess(monkeypatch, {"status": "playing", "seq": 4})
    try:
        assert at_table.a_game_table_is_live() is True
    finally:
        server.shutdown()


@pytest.mark.parametrize("status", ["checkmate", "stalemate", "draw", "resigned", "ended", "idle"])
def test_a_chess_table_with_no_game_running_is_not_live(
    only_chess_can_say_yes, monkeypatch, status
):
    server = _chess(monkeypatch, {"status": status})
    try:
        assert at_table.a_game_table_is_live() is False
    finally:
        server.shutdown()


def test_a_chess_table_that_is_down_is_not_live(only_chess_can_say_yes, monkeypatch):
    monkeypatch.setenv("CHESS_TABLE_URL", "http://127.0.0.1:9")
    assert at_table.a_game_table_is_live() is False


def test_a_command_that_works_the_live_chess_folder_is_a_table_action():
    assert play_side.action_side(TABLE_CALL) == "play"


def test_the_chess_dev_folder_and_git_and_pytest_are_building_not_playing():
    dev = {
        "tool_name": "PowerShell",
        "tool_input": {"command": r"python C:\chess-play-dev\chess_server.py"},
    }
    git = {"tool_name": "PowerShell", "tool_input": {"command": r"cd C:\chess-play; git status"}}
    tests = {
        "tool_name": "PowerShell",
        "tool_input": {"command": r"python -m pytest C:\chess-play\test_chess_table.py"},
    }
    assert [play_side.action_side(p) for p in (dev, git, tests)] == ["work", "work", "work"]


# ---- the window -------------------------------------------------------------------------------------------------

STALE = {
    "is_stale": True,
    "never_loaded": False,
    "mode": "briefing_id",
    "reason": "briefing-id recall window exceeded",
}
STAMPED_AT = 100


@pytest.fixture
def table_state(tmp_path, monkeypatch):
    """The briefing was stamped at tool 100; `uses_since` says how many tool uses have passed; `live` is the table."""
    monkeypatch.setattr(play_side, "_marker_path", lambda: tmp_path / "play_side_last.json")
    play_side._cached.clear()

    class Dial:
        uses_since = 500
        live = True
        signal = STALE

    dial = Dial()
    monkeypatch.setattr("divineos.core.briefing_freshness.staleness_signal", lambda: dial.signal)
    monkeypatch.setattr(
        "divineos.core.briefing_id.current_tool_count", lambda: STAMPED_AT + dial.uses_since
    )
    monkeypatch.setattr(
        "divineos.core.briefing_id.is_fresh",
        lambda count, expiry=200, load_bearing=False: count - STAMPED_AT <= expiry,
    )
    monkeypatch.setattr(play_side, "game_is_live", lambda: dial.live)
    return dial


def test_a_table_action_at_a_live_chess_game_passes_past_the_ordinary_window(table_state):
    assert (
        hs.require_briefing_surface(TABLE_CALL) is None
    )  # 500 uses: stale by the ordinary 200, fresh by the table's


def test_the_table_window_is_wider_not_endless(table_state):
    table_state.uses_since = 200 * play_side.TABLE_WINDOW_FACTOR + 1
    out = hs.require_briefing_surface(TABLE_CALL)
    assert out is not None and out.refused is True


def test_a_work_action_at_the_same_moment_still_meets_the_ordinary_window(table_state):
    out = hs.require_briefing_surface(WORK_CALL)
    assert out is not None and out.refused is True and "briefing-id" in out.reason


def test_a_table_action_when_no_game_is_live_meets_the_ordinary_window(table_state):
    table_state.live = False
    out = hs.require_briefing_surface(TABLE_CALL)
    assert out is not None and out.refused is True


def test_a_briefing_never_loaded_is_still_refused_at_a_table(table_state):
    table_state.signal = {
        "is_stale": True,
        "never_loaded": True,
        "mode": "never_loaded",
        "reason": "never loaded",
    }
    out = hs.require_briefing_surface(TABLE_CALL)
    assert out is not None and out.refused is True and "has not been loaded" in out.reason


def test_a_fresh_briefing_passes_either_way(table_state):
    table_state.signal = {
        "is_stale": False,
        "never_loaded": False,
        "mode": "briefing_id",
        "reason": "",
    }
    assert hs.require_briefing_surface(TABLE_CALL) is None
    assert hs.require_briefing_surface(WORK_CALL) is None


def test_a_table_check_that_cannot_run_falls_back_to_the_ordinary_refusal(table_state, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("table unreadable")

    monkeypatch.setattr(play_side, "table_window_holds", boom)
    out = hs.require_briefing_surface(TABLE_CALL)
    assert out is not None and out.refused is True


def test_the_factor_is_a_real_widening():
    assert play_side.TABLE_WINDOW_FACTOR >= 3


# ---- Aria's additions from the Breaker pass (walk-dcf0888367d9) ---------------------------------------------------


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_the_same_chess_command_is_a_table_action_through_either_shell(tool):
    call = {"tool_name": tool, "tool_input": {"command": "python C:/chess-play/seat.py aria state"}}
    assert play_side.action_side(call) == "play"


def test_a_compound_command_that_only_names_the_chess_folder_still_counts_as_play_and_that_is_pinned():
    """Known limit, written down so it cannot grow quietly: the sort reads a path in the command text, so a command
    that merely names the folder is a table action. It widens only the briefing's recall window; every other gate runs."""
    call = {"tool_name": "Bash", "tool_input": {"command": "echo C:/chess-play/ && del x.txt"}}
    assert play_side.action_side(call) == "play"


def test_the_window_edge_is_pinned_on_both_sides(table_state):
    table_state.uses_since = 200 * play_side.TABLE_WINDOW_FACTOR
    assert hs.require_briefing_surface(TABLE_CALL) is None
    table_state.uses_since = 200 * play_side.TABLE_WINDOW_FACTOR + 1
    out = hs.require_briefing_surface(TABLE_CALL)
    assert out is not None and out.refused is True


@pytest.mark.parametrize("tool", ["Bash", "PowerShell"])
def test_the_gates_own_cure_passes_through_either_shell(table_state, tool):
    """The gate must never refuse its own remedy (#98). Last night divineos briefing-id was refused through PowerShell
    because the exemption read only the Bash tool. Control: the same shell with a work command is still refused."""
    cure = {
        "tool_name": tool,
        "tool_input": {"command": "divineos briefing-id 0123456789abcdef0123456789abcdef"},
    }
    work = {"tool_name": tool, "tool_input": {"command": "python build_something.py"}}
    assert hs.require_briefing_surface(cure) is None
    out = hs.require_briefing_surface(work)
    assert out is not None and out.refused is True


@pytest.mark.parametrize(
    "line",
    [
        "divineos briefing-id 0123456789abcdef0123456789abcdef; Remove-Item x.txt",
        "divineos briefing-id 0123456789abcdef0123456789abcdef && del x.txt",
        "divineos briefing-id 0123456789abcdef0123456789abcdef | Out-File x.txt",
    ],
)
def test_powershell_treats_a_chained_line_exactly_as_bash_does(table_state, line):
    """The bypass check lets a chained line through when ANY segment is the cure (`cd x && divineos briefing` has to
    work), so a line that starts with the cure and does other work is allowed. That is the long-standing Bash rule and
    this change gives PowerShell no more and no less: pinned as parity so neither shell can drift from the other."""
    bash = hs.require_briefing_surface({"tool_name": "Bash", "tool_input": {"command": line}})
    shell = hs.require_briefing_surface(
        {"tool_name": "PowerShell", "tool_input": {"command": line}}
    )
    assert (bash is None) == (shell is None)


def test_a_work_action_when_no_game_is_live_meets_the_ordinary_window(table_state):
    """The fourth corner of the square: work action and no live game."""
    table_state.live = False
    out = hs.require_briefing_surface(WORK_CALL)
    assert out is not None and out.refused is True


def test_a_broken_table_check_says_so_on_the_refusal(table_state, monkeypatch):
    """A widening that fails must show on the screen, never quietly bring the freeze back."""

    def boom(*a, **k):
        raise RuntimeError("table unreadable")

    monkeypatch.setattr(play_side, "table_window_holds", boom)
    out = hs.require_briefing_surface(TABLE_CALL)
    assert (
        out is not None
        and out.refused is True
        and "table window check failed: RuntimeError" in out.reason
    )


def test_a_chess_table_that_answers_after_the_cap_is_not_live(only_chess_can_say_yes, monkeypatch):
    """A slow table must give the ordinary refusal, never an error and never a free pass."""
    import time

    class Slow(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            time.sleep(1.6)
            try:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({"status": "playing"}).encode())
            except OSError:
                pass

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Slow)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("CHESS_TABLE_URL", f"http://127.0.0.1:{server.server_port}")
    try:
        assert at_table.a_game_table_is_live() is False
    finally:
        server.shutdown()
