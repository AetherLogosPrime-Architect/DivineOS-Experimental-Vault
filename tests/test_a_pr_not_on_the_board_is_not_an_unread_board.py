"""A fix missing from a board that loaded fine is not the same fact as a board that could not load.

2026-11-26, Aether asked what stations were holding 795, 797, 800, 821 and 841. `landing homework`
said "the readiness board could not be read" for all of them, and `landing status` showed four of
them as "still held by board". Read through a second door (the board's own roster): the board loaded
fine, listed 50 of the 72 open PRs, and four of the five asked about were simply not on it. One
sentence was carrying two facts, "could not look" and "looked and it is not there", which is the
collapse this house has named many times and keeps rebuilding.

What these pin:
  - a PR absent from a board that was read gets its own named hold, distinct from the unread-board
    hold, so the status line says which fact it is;
  - READY stays impossible for it (nothing is satisfied by being unlisted);
  - `landing homework` says "not on the board" for an absent PR and keeps "could not be read" for a
    board that really failed, with the board's reason;
  - 841-shaped PRs that ARE on the board are unchanged.
"""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import click
from click.testing import CliRunner

from divineos.core.build_flow import Status as FlowStatus
from divineos.core.landing_status import READY, classify_pile

HEAD = "15b17f3150c1297506f4d47afbe33c57dfe4616a"


def _pile(*numbers: int) -> list[dict]:
    return [{"number": n, "headRefName": f"branch-{n}", "headRefOid": HEAD} for n in numbers]


def _letters_confirming(pr: int) -> dict[str, str]:
    return {
        "aletheia-to-aether-2026-11-20-x.md": f"> CONFIRMS: #{pr} at 15b17f315. — Aletheia Sophia Risner, 2026-11-20"
    }


def test_a_pr_missing_from_a_read_board_is_not_labelled_as_an_unread_board() -> None:
    rows = classify_pile(_pile(795), _letters_confirming(795), date(2026, 11, 26), {841: ()})
    detail = rows[0][1].detail
    assert "not on the board" in detail
    assert "held by board" not in detail


def test_an_unread_board_still_says_unread() -> None:
    rows = classify_pile(_pile(795), _letters_confirming(795), date(2026, 11, 26), None)
    assert "held by board" in rows[0][1].detail


def test_being_unlisted_never_makes_a_pr_ready() -> None:
    rows = classify_pile(_pile(795), _letters_confirming(795), date(2026, 11, 26), {841: ()})
    assert rows[0][1].label != READY


def test_a_pr_on_the_board_with_nothing_held_is_still_ready() -> None:
    rows = classify_pile(_pile(841), _letters_confirming(841), date(2026, 11, 26), {841: ()})
    assert rows[0][1].label == READY


def _board(*prs: int):
    """A readiness board that loaded, listing the given PRs with one unmet station each."""
    station = SimpleNamespace(
        station="2-council", status=FlowStatus.MISSING, detail="covers 0 of 3"
    )
    return [SimpleNamespace(number=n, stations=[station]) for n in prs]


def _invoke_homework(monkeypatch, collected, pr: int):
    from divineos.cli import build_flow_commands, landing_commands

    monkeypatch.setattr(build_flow_commands, "collect", lambda: collected)
    monkeypatch.setattr(
        landing_commands, "_pr_facts", lambda n: {"headRefName": "b", "headRefOid": HEAD}
    )
    monkeypatch.setattr(landing_commands, "_changed_files", lambda branch: ["a.py"])
    monkeypatch.setattr(landing_commands, "read_letters", lambda: {})
    cli = click.Group()
    landing_commands.register(cli)
    return CliRunner().invoke(cli, ["landing", "homework", str(pr)])


def test_homework_says_not_on_the_board_for_an_absent_pr(monkeypatch) -> None:
    result = _invoke_homework(monkeypatch, (_board(841, 857), "", ()), 795)
    assert "not on the readiness board" in result.output
    assert "could not be read" not in result.output


def test_homework_still_says_could_not_be_read_when_the_board_failed(monkeypatch) -> None:
    result = _invoke_homework(monkeypatch, (None, "gh timed out", ()), 795)
    assert "could not be read" in result.output
    assert "gh timed out" in result.output


def test_homework_names_the_stations_for_a_pr_that_is_on_the_board(monkeypatch) -> None:
    result = _invoke_homework(monkeypatch, (_board(841), "", ()), 841)
    assert "2-council" in result.output or "council" in result.output
    assert "not on the readiness board" not in result.output
