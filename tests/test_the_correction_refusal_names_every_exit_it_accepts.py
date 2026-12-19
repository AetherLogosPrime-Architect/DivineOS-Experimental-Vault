"""The correction refusal must name the honest exits it already accepts.

On 2026-12-18 a real slip could not be logged: the refusal listed only
"structural fix:" or "behavior change:", the next line demanded a file path,
and a sentence at the bottom said there was "no honest no-fix escape line".
The log in fact accepts two honest exits for a fix that is not built yet,
"structural fix owed:" and "structure not yet found:", and the reader never saw
them, told Dad none existed, and used a bypass it did not need.

These tests drive the real command through the real registration and pin what
the refusal says, in the two ways a fix can be missing.
"""

from __future__ import annotations

import click
from click.testing import CliRunner

from divineos.cli import correction_commands

_NO_FIX = (
    "root cause: I skimmed the first line of a refusal and stopped reading. "
    "positives: it named a class of hidden exit."
)
_HABIT_ONLY = _NO_FIX + " behavior change: I will read the whole refusal next time."


def _file(text: str):
    cli = click.Group()
    correction_commands.register(cli)
    return CliRunner().invoke(cli, ["correction", text])


def test_refusal_for_no_fix_names_both_honest_exits():
    result = _file(_NO_FIX)
    assert result.exit_code != 0, result.output
    assert "structural fix owed:" in result.output
    assert "structure not yet found:" in result.output


def test_refusal_for_a_habit_only_fix_names_both_honest_exits():
    result = _file(_HABIT_ONLY)
    assert result.exit_code != 0, result.output
    assert "structural fix owed:" in result.output
    assert "structure not yet found:" in result.output


def test_refusal_no_longer_says_there_is_no_exit():
    result = _file(_NO_FIX)
    assert "no honest no-fix escape line" not in result.output
    assert "owe" in result.output.lower()


def test_the_exit_it_names_actually_files_the_correction():
    owed = _NO_FIX + (
        " structural fix owed: reword the refusal so it names the two exits it accepts, "
        "which needs the full build flow and cannot be done in this turn"
    )
    result = _file(owed)
    assert result.exit_code == 0, result.output
    assert "FILED OWING" in result.output
