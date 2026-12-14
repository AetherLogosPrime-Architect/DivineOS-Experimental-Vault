"""The router's cut count reads the tail of the seat's own fire log, with a denominator, and a briefing row shows it.

2026-12-14. The `withheld` row (7a6aea4f3) records a surface the final packing cut, and nothing read it: written, not
built. This is the reader, the smallest slice of the walked 2026-11-12 pulse-reader draft. Walk walk-954744bb776b.

What each test pins comes from a finding in that walk: dispatches are the distinct times among rows that are NOT cut
rows, because the cut rows are written a few milliseconds after the spoke rows (Polya); the numerator and denominator
are kept per event, since a single number hides a lane cut every time (Einstein); the window never starts before the
writer existed, so a day of dispatches that could not show a cut is not counted as clean (Holmes); the row is promoted
by its own stale count when something was cut (Bengio); it says router-packed surfaces only (Kahneman); and the
drill-down is a command that runs (Tannen).

NOT CLAIMED: that zero cuts means no line is being lost (a shell hook's text or the table hook's drawer filing is
outside this count; the arrival control is the check on that), or that another seat's dispatches are absent from the
denominator while both seats still share one log file.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import router_cuts as rc

NOW = 1_800_000_000.0
#: The module's real floor, captured at import, before the fixture below swaps it out for the counting tests.
REAL_FLOOR = rc.WRITER_SINCE


@pytest.fixture(autouse=True)
def _writer_began_long_ago(monkeypatch):
    """Most tests are about counting; the one about the writer's start sets its own floor."""
    monkeypatch.setattr(rc, "WRITER_SINCE", 0.0)


def _write(path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def _spoke(event, t, surface="alpha"):
    return {"t": t, "event": event, "surface": surface, "state": "spoke"}


def _cut(event, t, surface="second"):
    return {"t": t, "event": event, "surface": surface, "state": "withheld", "bytes": 6001}


def test_one_cut_of_three_dispatches_is_read_as_one_of_three_not_one_of_four(tmp_path):
    """The cut row is written later than its dispatch's spoke rows; its time must not make a fourth dispatch."""
    log = tmp_path / "fires.jsonl"
    rows = []
    for i in range(3):
        t = NOW - 600 + i * 100
        rows.append(_spoke("UserPromptSubmit", t))
    rows.append(_cut("UserPromptSubmit", NOW - 600 + 200 + 0.004))
    _write(log, rows)
    c = rc.count_cuts(log, now=NOW)
    assert c.state == "read"
    assert c.per_event["UserPromptSubmit"] == (1, 3)
    assert c.cut_surfaces[("UserPromptSubmit", "second")] == 1


def test_a_log_with_dispatches_and_no_cuts_reads_zero_of_n_and_says_it_was_read(tmp_path):
    log = tmp_path / "fires.jsonl"
    _write(log, [_spoke("Stop", NOW - 300), _spoke("Stop", NOW - 200)])
    c = rc.count_cuts(log, now=NOW)
    assert c.state == "read" and c.per_event["Stop"] == (0, 2)


def test_each_event_keeps_its_own_numerator_and_denominator(tmp_path):
    log = tmp_path / "fires.jsonl"
    rows = [_spoke("UserPromptSubmit", NOW - 500), _cut("UserPromptSubmit", NOW - 499.9)]
    rows += [_spoke("PostToolUse", NOW - 400 + i) for i in range(9)]
    _write(log, rows)
    c = rc.count_cuts(log, now=NOW)
    assert c.per_event == {"UserPromptSubmit": (1, 1), "PostToolUse": (0, 9)}


def test_a_missing_log_says_it_could_not_read_not_zero(tmp_path):
    c = rc.count_cuts(tmp_path / "no_such.jsonl", now=NOW)
    assert c.state == "could-not-read" and "no_such" in c.detail


def test_a_log_that_cannot_be_opened_says_it_could_not_read(tmp_path):
    folder = tmp_path / "is_a_folder.jsonl"
    folder.mkdir()
    assert rc.count_cuts(folder, now=NOW).state == "could-not-read"


def test_a_log_with_nothing_inside_the_window_says_empty_not_zero_cuts(tmp_path):
    log = tmp_path / "fires.jsonl"
    _write(log, [_spoke("Stop", NOW - 3 * 86_400)])
    c = rc.count_cuts(log, now=NOW)
    assert c.state == "empty" and c.per_event == {}


def test_rows_older_than_a_day_are_not_counted(tmp_path):
    log = tmp_path / "fires.jsonl"
    _write(
        log,
        [
            _spoke("Stop", NOW - 2 * 86_400),
            _cut("Stop", NOW - 2 * 86_400),
            _spoke("Stop", NOW - 60),
        ],
    )
    assert rc.count_cuts(log, now=NOW).per_event == {"Stop": (0, 1)}


def test_the_window_never_starts_before_the_cut_writer_existed(tmp_path, monkeypatch):
    """A dispatch from before the writer could not have shown a cut, so counting it would call it clean."""
    log = tmp_path / "fires.jsonl"
    monkeypatch.setattr(rc, "WRITER_SINCE", NOW - 1000)
    _write(log, [_spoke("Stop", NOW - 5000), _spoke("Stop", NOW - 500)])
    assert rc.count_cuts(log, now=NOW).per_event == {"Stop": (0, 1)}


def test_a_log_bigger_than_the_tail_reads_whole_rows_only(tmp_path, monkeypatch):
    log = tmp_path / "fires.jsonl"
    _write(log, [_spoke("Stop", NOW - 3000 + i) for i in range(300)])
    monkeypatch.setattr(rc, "TAIL_BYTES", 2000)
    c = rc.count_cuts(log, now=NOW)
    assert c.state == "read" and c.bad_lines == 0
    assert 0 < c.per_event["Stop"][1] < 300, "control: it read a tail, not the whole file"


def test_the_briefing_has_the_row_and_it_comes_from_this_reader():
    from divineos.core import briefing_dashboard as bd

    assert bd._row_router_cuts in bd._ROW_FNS


def test_the_row_always_shows_with_its_denominator_scope_and_cross_check(tmp_path, monkeypatch):
    from divineos.core import briefing_dashboard as bd

    log = tmp_path / "fires.jsonl"
    import time

    t0 = time.time() - 120
    _write(log, [_spoke("UserPromptSubmit", t0), _spoke("UserPromptSubmit", t0 + 1)])
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(log))
    row = bd._row_router_cuts()
    assert row is not None and row.area == "Router cuts"
    assert row.count == 0 and row.stale_count == 0
    for must in (
        "0 cut of 2 dispatches",
        "router-packed surfaces only",
        "UserPromptSubmit 0/2",
        "arrival-control",
    ):
        assert must in row.detail, must
    assert row.drill_down == "python -m divineos.core.router_cuts"


def test_a_cut_promotes_the_row_by_its_own_stale_count(tmp_path, monkeypatch):
    from divineos.core import briefing_dashboard as bd

    import time

    log = tmp_path / "fires.jsonl"
    t0 = time.time() - 120
    _write(log, [_spoke("Stop", t0), _spoke("Stop", t0 + 1), _cut("Stop", t0 + 1.01)])
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(log))
    row = bd._row_router_cuts()
    assert row.count == 1 and row.stale_count == 1 and "1 cut of 2 dispatches" in row.detail


def test_an_unreadable_log_makes_a_loud_row_never_nothing(tmp_path, monkeypatch):
    from divineos.core import briefing_dashboard as bd

    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "gone.jsonl"))
    row = bd._row_router_cuts()
    assert row is not None and row.stale_count >= 1 and "could not read" in row.detail


def test_running_the_module_prints_the_cut_surfaces_by_event(tmp_path, monkeypatch, capsys):
    import time

    log = tmp_path / "fires.jsonl"
    t0 = time.time() - 120
    _write(log, [_spoke("Stop", t0), _cut("Stop", t0 + 0.01, surface="second_surface")])
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(log))
    rc.main()
    out = capsys.readouterr().out
    assert "second_surface" in out and "Stop" in out and "1 cut of 1 dispatches" in out


# --- The follow-up (walk-97c22492807c): the row was registered in a list only the legacy briefing prints. -------------
#
# The default briefing is the multiplex panel form, and `render_dashboard` is called only under `if legacy:` in
# knowledge_commands. A test that the row is in `_ROW_FNS` could never fail on whether the text reaches the briefing I
# read (Popper), so these go through the real default panel path (Wayne: a surface is plugged in only if its text is in
# the real briefing output).


def _cut_log(tmp_path, monkeypatch):
    import time

    log = tmp_path / "fires.jsonl"
    t0 = time.time() - 120
    _write(log, [_spoke("Stop", t0), _spoke("Stop", t0 + 1), _cut("Stop", t0 + 1.01)])
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(log))


def _router_cuts_panels(builder_name="_sometimes_essential_for_context"):
    from divineos.core import multiplex_panels as mp

    panels = getattr(mp, builder_name)("chatting")
    return [p for p in panels if p.name == "router_cuts"]


def test_the_default_briefing_builds_a_router_cuts_panel_through_the_real_path(
    tmp_path, monkeypatch
):
    from divineos.core.multiplex_panels import build_panels

    _cut_log(tmp_path, monkeypatch)
    found = [p for p in build_panels("chatting") if p.name == "router_cuts"]
    assert len(found) == 1, "the default briefing carries no router cuts panel"
    assert "1 cut of 2 dispatches" in found[0].content


def test_the_panel_names_the_command_that_lists_what_was_cut(tmp_path, monkeypatch):
    _cut_log(tmp_path, monkeypatch)
    (panel,) = _router_cuts_panels()
    assert panel.drill_down == rc.DRILL_DOWN
    assert "router-packed surfaces only" in panel.content


def test_the_panel_is_the_row_voiced_not_a_second_count(tmp_path, monkeypatch):
    from divineos.core import briefing_dashboard as bd

    _cut_log(tmp_path, monkeypatch)
    (panel,) = _router_cuts_panels()
    assert bd._row_router_cuts().detail in panel.content


def test_the_panel_speaks_when_nothing_was_cut_and_shows_its_denominator(tmp_path, monkeypatch):
    import time

    log = tmp_path / "fires.jsonl"
    t0 = time.time() - 120
    _write(log, [_spoke("Stop", t0), _spoke("Stop", t0 + 1)])
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(log))
    (panel,) = _router_cuts_panels()
    assert "0 cut of 2 dispatches" in panel.content


def test_the_panel_speaks_when_the_log_cannot_be_read(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(tmp_path / "gone.jsonl"))
    (panel,) = _router_cuts_panels()
    assert "could not read" in panel.content


def test_the_window_floor_excludes_her_last_shared_row_and_counts_the_next(tmp_path, monkeypatch):
    """The floor is two facts in one number: the writer began, and the two seats stopped sharing the log. Aria's last row
    in the shared file was at 1797283451.214; that row is outside the window and the instant after it is inside."""
    assert REAL_FLOOR >= 1_797_283_451.214
    monkeypatch.setattr(rc, "WRITER_SINCE", REAL_FLOOR)
    log = tmp_path / "fires.jsonl"
    _write(log, [_spoke("Stop", 1_797_283_451.214), _spoke("Stop", REAL_FLOOR)])
    assert rc.count_cuts(log, now=REAL_FLOOR + 1000).per_event == {"Stop": (0, 1)}


def test_the_line_no_longer_speaks_of_another_seat(tmp_path):
    log = tmp_path / "fires.jsonl"
    _write(log, [_spoke("Stop", NOW - 60)])
    assert "another seat" not in rc.describe(rc.count_cuts(log, now=NOW))


def test_the_module_output_names_the_checkout_with_no_marker_caveat(tmp_path, monkeypatch, capsys):
    log = tmp_path / "fires.jsonl"
    import time

    _write(log, [_spoke("Stop", time.time() - 60)])
    monkeypatch.setenv("DIVINEOS_HOOK_FIRES_LOG", str(log))
    rc.main()
    assert "no marker" in capsys.readouterr().out
