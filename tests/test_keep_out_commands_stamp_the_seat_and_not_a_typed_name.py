"""`his-words keep-out` stamps WHICH SEAT marked a line, and the seat comes from the house, not from a typed name.

Aether's commit (95a33a1b2) typed a seat name as the default of `--by`, so on the other seat every mark would
have carried his name. That is the fault #877 removes everywhere (every default follows the seat). The list is
shared by both seats, so its entries are the only place that says who judged a line: a wrong name there is a wrong
record of whose judgement it was. Design:
docs/drafts/the_he_said_this_before_door_keeps_out_the_lines_he_said_in_pain_carried_to_my_seat_draft_2026-12-07.md

The door's own function is stood in for (it would write the real shared list); what is checked is the name the
command hands it.
"""

from __future__ import annotations

import pytest
from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import his_words_door as door
from divineos.core import sibling_audit_rounds

FP = "0123456789abcdef"


@pytest.fixture
def handed_over(monkeypatch):
    seen: dict[str, str] = {}

    def fake_keep_out(passage="", *, fp="", why, by, on, **kwargs):
        seen.update(by=by, fp=fp, why=why)
        return fp

    monkeypatch.setattr(door, "keep_out", fake_keep_out)
    return seen


@pytest.mark.parametrize("seat", ["aria", "aether"])
def test_the_mark_is_stamped_with_the_seat_that_made_it(handed_over, monkeypatch, seat):
    monkeypatch.setattr(sibling_audit_rounds, "this_seat", lambda: seat)
    result = CliRunner().invoke(
        cli, ["his-words", "keep-out", "--fp", FP, "--why", "a described line"]
    )
    assert result.exit_code == 0, result.output
    assert handed_over["by"] == seat


def test_a_seat_that_cannot_be_told_is_stamped_unknown_not_guessed(handed_over, monkeypatch):
    monkeypatch.setattr(sibling_audit_rounds, "this_seat", lambda: None)
    CliRunner().invoke(cli, ["his-words", "keep-out", "--fp", FP, "--why", "a described line"])
    assert handed_over["by"] == "unknown-seat"
