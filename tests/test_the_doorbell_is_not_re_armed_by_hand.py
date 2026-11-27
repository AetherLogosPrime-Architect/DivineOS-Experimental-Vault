"""Re-arming the letter doorbell by hand is a retired rule, and no teaching surface may state it as current.

The Stop hook ``letter_bell_rearm_stop.sh`` starts the bell by itself at the end of every reply. Measured on the aria
seat on 2026-11-27 in ``bell_rearm_log.txt``: 22 automatic starts and 21 real rings (each one woke her with the letter),
against 60 passes skipped because a bell was "already up", which was the one she had armed by hand. Hand-arming made the
working machine stand aside and kept the net's retirement bar (``core/bell_net.py``, which counts only automatic STARTS)
at 31 of 100. The lesson was still served as current by the ``aria-letter`` skill ("re-arm it after it rings") and
carried into her own summaries. This is the retired-rules archive's job: a rule changed, and the place that teaches it
kept serving the old one. The guard matches phrases and cannot find a restated rule; the count of automatic starts,
not the text, is the real measure that the habit stopped. Every refusal has a control that passes.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parent.parent
_CHECKER = _REPO / "scripts" / "check_retired_rules_not_served.py"
RULE_ID = "rearm-the-doorbell-by-hand"


@pytest.fixture(scope="module")
def checker():
    spec = importlib.util.spec_from_file_location("retired_rules_checker_doorbell", _CHECKER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def rule(checker):
    found = [r for r in checker.load_register() if r.rule_id == RULE_ID]
    assert len(found) == 1, f"the register must hold exactly one entry with id {RULE_ID!r}"
    return found[0]


def _surface(tmp_path: Path, line: str) -> Path:
    path = tmp_path / "teaching.md"
    path.write_text(line + "\n", encoding="utf-8")
    return path


def test_the_register_holds_the_rule_with_its_successor_named(rule):
    assert "letter_bell_rearm_stop.sh" in rule.successor
    assert len(rule.patterns) >= 3


@pytest.mark.parametrize(
    "line",
    [
        "It rings once and exits, so re-arm it after it rings; the Stop hook holds any reply.",
        "Re-arm the doorbell after each ring.",
        "Re-arming the bell after every ring is mine to do.",
        "Then re-arm the letter bell at the end of every reply.",
    ],
)
def test_each_old_phrasing_is_found(checker, rule, tmp_path, line):
    hits, unreadable = checker.find_hits([rule], [_surface(tmp_path, line)])
    assert len(hits) == 1 and unreadable == []


@pytest.mark.parametrize(
    "line",
    [
        "The Stop hook letter_bell_rearm_stop.sh starts the bell by itself at the end of every reply, "
        "so there is nothing to re-arm by hand.",
        "Only when the net letter_doorbell_alive_stop.py holds a reply, arm by hand with "
        "bash scripts/letter_doorbell.sh <seat>, in the background.",
        "The bell rings once and exits, and the Stop hook arms the next one.",
    ],
)
def test_control_the_true_sentences_are_not_flagged(checker, rule, tmp_path, line):
    hits, _ = checker.find_hits([rule], [_surface(tmp_path, line)])
    assert hits == []


def test_a_deliberate_mention_is_allowed_so_the_entry_can_say_what_it_retired(
    checker, rule, tmp_path
):
    hits, _ = checker.find_hits(
        [rule], [_surface(tmp_path, "It used to say re-arm it after it rings.  RETIRED-RULE-OK")]
    )
    assert hits == []


def test_no_surface_the_house_hands_me_states_it_as_current(checker, rule):
    hits, unreadable = checker.find_hits([rule], checker.scanned_files())
    assert unreadable == []
    where = [f"{h.path.relative_to(_REPO).as_posix()}:{h.lineno}" for h in hits]
    assert where == [], f"a retired rule is still being served: {where}"
