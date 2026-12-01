"""The tool-trust store has a command a person can run, and an empty or thin record never reads as a clean bill.

WHY THIS EXISTS. `core/tool_trust.py` (2026-06-13, Dad's principle: tool trust is calibrated, never 100 percent, earned by
checked truthfulness) is a finished store with tests and no caller. 2026-11-19: `divineos trust register|check|list` is the
caller, and the first real use records the instruments checked that day, with the evidence for each. The store's own rule
is kept: a check needs at least 20 characters of evidence, an unknown instrument is refused, and an empty record says EMPTY
and says that is not the same as everything being trusted (the same rule `divineos instruments` holds for liveness).

WHAT IS PINNED, through the real CLI and the real store (home isolated by the test runner):
  * register creates an instrument; registering the same id again says it already exists;
  * a check with bare evidence is refused with the reason, and a check on an unknown instrument is refused, and in both
    cases nothing is recorded;
  * `list` on an empty store says EMPTY and says that is not trust;
  * a CONTROL: one truthful and one contradicted check give different scores, so the number can move;
  * every list says the record is self-graded, so the number is read as a diary and not as an audit.
"""

from __future__ import annotations

from click.testing import CliRunner

from divineos.cli import cli
from divineos.core import tool_trust

GOOD = "compared the reading with the real command output and they agreed"


def _trust(*args: str):
    return CliRunner().invoke(cli, ["trust", *args])


def test_register_creates_and_a_second_register_says_it_already_exists() -> None:
    first = _trust(
        "register",
        "orphan-check",
        "--kind",
        "script",
        "--description",
        "lists modules with no caller",
    )
    assert first.exit_code == 0, first.output
    assert "registered" in first.output
    second = _trust(
        "register",
        "orphan-check",
        "--kind",
        "script",
        "--description",
        "lists modules with no caller",
    )
    assert second.exit_code == 0 and "already registered" in second.output


def test_a_check_with_bare_evidence_is_refused_and_records_nothing() -> None:
    _trust(
        "register",
        "orphan-check",
        "--kind",
        "script",
        "--description",
        "lists modules with no caller",
    )
    result = _trust("check", "orphan-check", "--outcome", "truthful", "--evidence", "ok")
    assert result.exit_code != 0
    assert "20 characters" in result.output
    assert tool_trust.list_all()[0].checks_total == 0


def test_a_check_on_an_unknown_instrument_is_refused() -> None:
    result = _trust("check", "never-registered", "--outcome", "truthful", "--evidence", GOOD)
    assert result.exit_code != 0
    assert "register it first" in result.output
    assert tool_trust.list_all() == []


def test_an_empty_store_says_empty_and_says_that_is_not_trust() -> None:
    result = _trust("list")
    assert result.exit_code == 0, result.output
    assert "EMPTY" in result.output and "not the same" in result.output


def test_a_truthful_and_a_contradicted_check_give_different_scores() -> None:
    _trust("register", "good-tool", "--kind", "script", "--description", "reads what it says")
    _trust("register", "bad-tool", "--kind", "script", "--description", "said something false")
    assert _trust("check", "good-tool", "--outcome", "truthful", "--evidence", GOOD).exit_code == 0
    assert (
        _trust("check", "bad-tool", "--outcome", "contradicted", "--evidence", GOOD).exit_code == 0
    )
    good, bad = tool_trust.trust_score("good-tool"), tool_trust.trust_score("bad-tool")
    assert good is not None and bad is not None and good > bad


def test_the_list_says_the_record_is_self_graded_and_shows_the_counts() -> None:
    _trust("register", "good-tool", "--kind", "script", "--description", "reads what it says")
    _trust("check", "good-tool", "--outcome", "truthful", "--evidence", GOOD)
    result = _trust("list")
    assert result.exit_code == 0, result.output
    assert "graded myself" in result.output and "not an audit" in result.output
    assert "good-tool" in result.output and "1 check" in result.output
