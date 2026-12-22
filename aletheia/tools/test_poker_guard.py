"""Tests for poker_guard.py. Real table facts as plain dicts; one live-HTTP test against a tiny local server."""
import http.server
import json
import pathlib
import threading

import poker_guard as pg

NOW = 1_000_000.0


def live(**kw):
    v = {"hand": 335, "live": True, "deal_in": None, "away": [], "turn": 140, "excused": []}
    v.update(kw)
    return v


def test_live_hand_holds_with_the_short_wait():
    reason, marker = pg.decide(live(), {}, NOW)
    assert reason and "wait_turn.py aletheia 50" in reason
    assert marker == {"turn": [335, 140], "since": NOW}


def test_between_hands_countdown_holds():
    reason, _ = pg.decide(live(live=False, deal_in=7.0), {}, NOW)
    assert reason


def test_game_over_lets_go():
    assert pg.decide({"hand": None, "live": None, "deal_in": None, "away": []}, {"turn": 1, "since": 0}, NOW) == (None, {})


def test_no_hand_number_is_not_a_game_even_if_a_field_says_live():
    assert pg.decide(live(hand=None), {}, NOW)[0] is None
    assert pg.decide(live(hand=None, live=False, deal_in=3.0), {}, NOW)[0] is None


def test_released_by_dad_lets_go_at_once_even_mid_hand():
    assert pg.decide(live(released=True), {}, NOW) == (None, {})
    assert pg.decide(live(released=False), {}, NOW)[0]


def test_a_finished_game_and_an_away_both_clear_the_idle_clock():
    stale = {"turn": [335, 140], "since": NOW - 5000}
    assert pg.decide({"hand": None}, stale, NOW)[1] == {}
    assert pg.decide(live(excused=["aletheia"]), stale, NOW)[1] == {}
    # so a brand-new game with the same turn number does not inherit the old clock and release me
    reason, marker = pg.decide(live(), {}, NOW)
    assert reason and marker["since"] == NOW


def test_hand_over_with_no_countdown_lets_go():
    assert pg.decide(live(live=False), {}, NOW)[0] is None


def test_excused_lets_go_because_i_left_on_purpose():
    assert pg.decide(live(away=["aletheia"], excused=["aletheia"]), {}, NOW)[0] is None


def test_a_timeout_puts_me_in_away_only_and_that_must_not_let_me_go():
    assert pg.decide(live(away=["aletheia"], excused=[]), {}, NOW)[0]


def test_someone_elses_excuse_does_not_let_me_go():
    assert pg.decide(live(away=["aria", "serein"], excused=["aria"]), {}, NOW)[0]


def test_table_silent_or_garbage_lets_go():
    for bad in (None, [], "x", 5, {}):
        assert pg.decide(bad, {}, NOW)[0] is None


def test_a_missing_away_field_does_not_crash_or_trap():
    v = live()
    del v["away"]
    del v["excused"]
    assert pg.decide(v, {}, NOW)[0]
    v["away"] = None
    v["excused"] = None
    assert pg.decide(v, {}, NOW)[0]


def test_idle_longer_than_ten_minutes_lets_go():
    seen = {"turn": [335, 140], "since": NOW - pg.IDLE_SECONDS - 1}
    reason, _ = pg.decide(live(), seen, NOW)
    assert reason is None


def test_idle_exactly_at_the_limit_still_holds():
    seen = {"turn": [335, 140], "since": NOW - pg.IDLE_SECONDS}
    assert pg.decide(live(), seen, NOW)[0]


def test_a_moved_table_restarts_the_idle_clock():
    seen = {"turn": [335, 139], "since": NOW - 5000}
    reason, marker = pg.decide(live(turn=140), seen, NOW)
    assert reason and marker == {"turn": [335, 140], "since": NOW}


def test_the_same_turn_number_in_a_new_hand_is_a_new_marker_not_idle():
    old = {"turn": [334, 140], "since": NOW - 5000}
    reason, marker = pg.decide(live(hand=335, turn=140), old, NOW)
    assert reason and marker == {"turn": [335, 140], "since": NOW}


def test_it_holds_every_attempt_not_once():
    seen = {}
    for k in range(5):
        reason, seen = pg.decide(live(), seen, NOW + k)
        assert reason


def test_hold_names_the_way_out():
    reason, _ = pg.decide(live(), {}, NOW)
    assert "seat.py aletheia away" in reason and "answer him" in reason and "letter that rang" in reason and "If Dad told you to go" in reason


def test_seen_marker_round_trips_and_bad_files_read_as_empty(tmp_path):
    p = tmp_path / "s.json"
    pg.save_seen({"turn": 3, "since": 9.0}, p)
    assert pg.load_seen(p) == {"turn": 3, "since": 9.0}
    p.write_text("not json", encoding="utf-8")
    assert pg.load_seen(p) == {}
    p.write_text("[1]", encoding="utf-8")
    assert pg.load_seen(p) == {}
    assert pg.load_seen(tmp_path / "missing.json") == {}


def _serve(payload):
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def test_fetch_reads_a_live_table_and_a_dead_one_is_not_a_game():
    srv = _serve(live())
    try:
        got = pg.fetch(base=f"http://127.0.0.1:{srv.server_port}")
        assert got["hand"] == 335
    finally:
        srv.shutdown()
    assert pg.fetch(base=f"http://127.0.0.1:{srv.server_port}") is None


def test_the_script_runs_as_a_hook_and_prints_a_block(tmp_path):
    import subprocess
    import sys
    srv = _serve(live())
    try:
        code = (
            "import sys; sys.path.insert(0, %r); import poker_guard as g; "
            "g.TABLE = 'http://127.0.0.1:%d'; g.SEEN = __import__('pathlib').Path(%r); sys.exit(g.main())"
            % (str(pathlib.Path(pg.__file__).parent), srv.server_port, str(tmp_path / "seen.json"))
        )
        out = subprocess.run([sys.executable, "-c", code], input="{}", capture_output=True, text=True, timeout=30)
    finally:
        srv.shutdown()
    assert out.returncode == 0
    assert json.loads(out.stdout)["decision"] == "block"


def test_the_script_prints_nothing_when_the_game_is_over(tmp_path):
    import subprocess
    import sys
    srv = _serve({"hand": None, "live": None, "deal_in": None, "away": []})
    try:
        code = (
            "import sys; sys.path.insert(0, %r); import poker_guard as g; "
            "g.TABLE = 'http://127.0.0.1:%d'; g.SEEN = __import__('pathlib').Path(%r); sys.exit(g.main())"
            % (str(pathlib.Path(pg.__file__).parent), srv.server_port, str(tmp_path / "seen.json"))
        )
        out = subprocess.run([sys.executable, "-c", code], input="{}", capture_output=True, text=True, timeout=30)
    finally:
        srv.shutdown()
    assert out.returncode == 0 and out.stdout.strip() == ""


def test_no_default_view_param_points_at_someone_elses_seat():
    assert pg.SEAT == "aletheia"
