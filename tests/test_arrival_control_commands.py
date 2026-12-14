"""The arrival-control commands: start arms and prints no word, report records what reached me, status names each state.

Walk walk-08937fc4ebe8. The commands call the core module and decide nothing themselves.
"""

from __future__ import annotations

import click
import pytest
from click.testing import CliRunner

from divineos.cli import arrival_control_commands
from divineos.core import arrival_control as ac


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(ac, "_lane_path", lambda lane: tmp_path / f"arrival_{lane}.json")
    yield


def _cli() -> click.Group:
    @click.group()
    def cli() -> None:
        pass

    arrival_control_commands.register(cli)
    return cli


def test_start_prints_no_word_and_arms_both_lanes():
    out = CliRunner().invoke(_cli(), ["arrival-control", "start"])
    assert out.exit_code == 0, out.output
    assert "arrival-post-" not in out.output and "arrival-prompt-" not in out.output
    assert "Armed" in out.output and "takes a turn" in out.output


def test_status_before_any_start_says_not_started():
    out = CliRunner().invoke(_cli(), ["arrival-control", "status"])
    assert out.exit_code == 0, out.output
    assert "post" in out.output and "not-started" in out.output


def test_report_of_the_printed_word_is_arrived_and_status_shows_it():
    ac.start()
    printed = ac.surface_text("post")
    word = next(t for t in printed.split() if t.startswith("arrival-post-")).rstrip(".")
    out = CliRunner().invoke(_cli(), ["arrival-control", "report", "--lane", "post", "--saw", word])
    assert out.exit_code == 0, out.output
    assert "post lane: arrived" in out.output
    status = CliRunner().invoke(_cli(), ["arrival-control", "status"])
    assert "arrived" in status.output


def test_report_none_is_did_not_arrive():
    ac.start()
    ac.surface_text("prompt")
    out = CliRunner().invoke(
        _cli(), ["arrival-control", "report", "--lane", "prompt", "--saw", "none"]
    )
    assert "prompt lane: did-not-arrive" in out.output


def test_an_unknown_lane_is_refused_by_the_command_not_passed_to_a_file_path():
    out = CliRunner().invoke(
        _cli(), ["arrival-control", "report", "--lane", "../x", "--saw", "none"]
    )
    assert out.exit_code != 0


def test_status_shows_printed_unreported_with_an_age():
    ac.start()
    ac.surface_text("post")
    out = CliRunner().invoke(_cli(), ["arrival-control", "status"])
    assert "printed-unreported" in out.output and "s ago" in out.output
