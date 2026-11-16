"""The alive-guard net retires only after enough automatic starts with no fallback, counted in EVENTS.

Dad, 2026-10-21: "never use time or days as a trial method, we use events or uses." The first version of
this bar said seven days; his own rule, resurfaced by the correction surface on 2026-11-16, says count
events. So the bar is a number of automatic START lines since the seat's last fallback line, read in log
order. Council walk-9e1ace756cff still stands for its other findings: the dangerous answer is the
explicit one (net_may_retire, default False); only a START line counts, because a bell kept up by hand
makes every pass a skip and hides whether the automatic path works; and the seat is matched as a whole
field, never as a substring of a line that mentions the other seat.
"""

from __future__ import annotations

from pathlib import Path

from divineos.core.bell_net import BAR_STARTS, net_may_retire, net_may_retire_from_file

FALLBACK = "fallback: no bell within 6s of the automatic re-arm; the net held the reply"


def _stamp(n: int) -> str:
    return f"2026-11-16T{(n // 3600) % 24:02d}:{(n // 60) % 60:02d}:{n % 60:02d}Z"


def _log(*rows: tuple[str, str]) -> str:
    return "\n".join(f"{_stamp(i)} {seat} {message}" for i, (seat, message) in enumerate(rows))


def _starts(seat: str, n: int) -> list[tuple[str, str]]:
    return [(seat, "start: arming the bell")] * n


def test_exactly_the_bar_of_starts_retires_the_net():
    assert net_may_retire(_log(*_starts("aria", BAR_STARTS)), "aria")


def test_one_start_short_of_the_bar_does_not():
    assert not net_may_retire(_log(*_starts("aria", BAR_STARTS - 1)), "aria")


def test_a_fallback_resets_the_count_to_zero():
    rows = _starts("aria", BAR_STARTS * 2) + [("aria", FALLBACK)] + _starts("aria", BAR_STARTS - 1)
    assert not net_may_retire(_log(*rows), "aria")
    rows = _starts("aria", BAR_STARTS * 2) + [("aria", FALLBACK)] + _starts("aria", BAR_STARTS)
    assert net_may_retire(_log(*rows), "aria")


def test_a_fallback_as_the_last_line_blocks_it():
    rows = _starts("aria", BAR_STARTS * 2) + [("aria", FALLBACK)]
    assert not net_may_retire(_log(*rows), "aria")


def test_skipped_passes_are_not_starts():
    """A bell kept up by hand makes every pass a skip; only the automatic path starting a bell counts."""
    skipped = [("aria", "skipped: a bell is already up (heartbeat 7s old)")] * (BAR_STARTS * 3)
    assert not net_may_retire(_log(*skipped), "aria")
    assert not net_may_retire(_log(*(skipped + _starts("aria", BAR_STARTS - 1))), "aria")


def test_rings_and_quiet_ends_are_not_starts_either():
    rows = [("aria", "end: ring, exit 2")] * BAR_STARTS + [
        ("aria", "end: quiet (bell exit 0: expired)")
    ] * BAR_STARTS
    assert not net_may_retire(_log(*rows), "aria")


def test_the_other_seats_fallback_does_not_touch_mine():
    rows = _starts("aria", BAR_STARTS) + [("aether", FALLBACK)]
    assert net_may_retire(_log(*rows), "aria")


def test_the_other_seats_starts_do_not_count_for_mine():
    assert not net_may_retire(_log(*_starts("aether", BAR_STARTS * 2)), "aria")


def test_a_message_that_names_the_other_seat_is_not_that_seats_line():
    """The seat is the second field, matched whole. A line of aether's that mentions aria is not aria's."""
    rows = _starts("aria", BAR_STARTS) + [
        ("aether", "fallback: aria sent a letter and the net held the reply")
    ]
    assert net_may_retire(_log(*rows), "aria")


def test_the_bar_has_no_clock_in_it():
    """Dad 2026-10-21: never days. The module reads event order only, so it must not import a clock at all."""
    import divineos.core.bell_net as module

    source = Path(module.__file__).read_text(encoding="utf-8")
    assert "datetime" not in source.replace("UTC timestamp", "")
    assert "import time" not in source


def test_an_empty_log_keeps_the_net():
    assert not net_may_retire("", "aria")


def test_malformed_lines_are_skipped_not_fatal_and_not_counted():
    junk = [
        "",
        "garbage",
        "not-a-date aria start: arming the bell",
        "2026-13-45T99:99:99Z aria start: x",
    ]
    assert not net_may_retire("\n".join(junk), "aria")
    assert net_may_retire("\n".join(junk) + "\n" + _log(*_starts("aria", BAR_STARTS)), "aria")


def test_an_unreadable_file_keeps_the_net(tmp_path: Path):
    assert not net_may_retire_from_file(tmp_path / "does_not_exist.txt", "aria")


def test_the_file_form_reads_the_same_answer(tmp_path: Path):
    log = tmp_path / "bell_rearm_log.txt"
    log.write_text(_log(*_starts("aria", BAR_STARTS)), encoding="utf-8")
    assert net_may_retire_from_file(log, "aria")
