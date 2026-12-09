"""The night says where his open asks are, and there is a command that prints them whole.

2026-12-09, Dad 7:56 AM: "noone has ever once asked.. are there any of dads asked still not done? never".
The 3 AM work note already puts "whatever of his is still open and unfinished" first, in his own order
(2026-11-23), but it named no place to look, and no command in the house printed his open rows: the only readers
were the prompt surface (which collapses a repeat by design) and a script I wrote by hand. A seat woken at 3 AM
was told to take his open asks and had nowhere to read them. So: `divineos his owed` prints them whole, and the
night notes (chores, work, work2) name it, with no numbers typed into the note (walk-cced8dbc830e, Hinton: the
count and age are read live from the store, never told).

NOT CLAIMED: a note cannot make a seat do the work (Penrose, same walk). What it can carry is the question, the
place to look, and a request to write the row and the step in the night notes so the other seat can check.
"""

from __future__ import annotations

import datetime
import importlib.util
from pathlib import Path

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import andrew_request_repeats as rr

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "night_timer_letter.py"
DAY = datetime.date(2026, 12, 9)
WORDS = "please make the circle part of the structure so that it cannot be dropped"
PLAIN = "He wants the circle built into the house so dropping it is not possible."


@pytest.fixture(autouse=True)
def isolated_home(monkeypatch, tmp_path):
    monkeypatch.setattr(rr, "divineos_home", lambda: tmp_path)


def _timer():
    spec = importlib.util.spec_from_file_location("night_timer_letter", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_command_prints_his_open_asks_whole_with_their_age():
    rr.open_request(WORDS, PLAIN)
    result = CliRunner().invoke(cli, ["his", "owed"])
    assert result.exit_code == 0, result.output
    assert PLAIN in result.output and "STILL OWED" in result.output


def test_with_nothing_owed_the_command_says_so_plainly():
    result = CliRunner().invoke(cli, ["his", "owed"])
    assert result.exit_code == 0, result.output
    assert "nothing" in result.output.lower()


def test_an_unreadable_store_is_said_not_read_as_nothing_owed(monkeypatch):
    monkeypatch.setattr(rr, "owed", lambda: None)
    result = CliRunner().invoke(cli, ["his", "owed"])
    assert "could not be read" in result.output


def test_a_row_he_has_closed_is_not_listed():
    rid = rr.open_request(WORDS, PLAIN)
    rr.mark_landed(rid, "that actually landed, i can see the difference now")
    result = CliRunner().invoke(cli, ["his", "owed"])
    assert PLAIN not in result.output


def test_a_huge_row_cannot_flood_the_screen():
    rr.open_request("x" * 6000 + "\nsecond line", PLAIN)
    result = CliRunner().invoke(cli, ["his", "owed"])
    assert result.exit_code == 0 and len(result.output) < 3000


def test_looking_changes_nothing():
    """Dijkstra, walk-f5e595249763: reading his asks is not sorting, tying or closing them."""
    rr.open_request(WORDS, PLAIN)
    before = [(o.request_id, o.times_asked) for o in rr.owed()]
    CliRunner().invoke(cli, ["his", "owed"])
    CliRunner().invoke(cli, ["his", "owed"])
    assert [(o.request_id, o.times_asked) for o in rr.owed()] == before


@pytest.mark.parametrize("slot", ["chores", "work", "work2"])
def test_the_work_hours_name_the_command_and_ask_for_the_row_and_the_step(tmp_path, slot):
    text = " ".join(
        _timer().write_note("aria", DAY, tmp_path / slot, slot).read_text(encoding="utf-8").split()
    )
    assert "divineos his owed" in text, slot
    assert "row" in text and "step" in text, slot


@pytest.mark.parametrize("slot", ["begin", "rest", "reflect", "tick"])
def test_the_other_slots_are_left_alone(tmp_path, slot):
    text = _timer().write_note("aria", DAY, tmp_path / slot, slot).read_text(encoding="utf-8")
    assert "his owed" not in text, slot


def test_no_number_is_typed_into_the_note(tmp_path):
    """Hinton: the count and age are read live from the store, never told by the note."""
    for slot in ("chores", "work", "work2"):
        text = _timer().write_note("aria", DAY, tmp_path / slot, slot).read_text(encoding="utf-8")
        assert "77" not in text and "days old" not in text, slot
