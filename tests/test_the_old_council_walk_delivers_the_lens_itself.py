"""`divineos council walk` puts the lens in front of me when it is not loaded, instead of sending me to fetch it.

Draft: docs/drafts/the_old_council_walk_delivers_the_lens_itself_draft_2026-11-20.md.
Dad 2026-11-20: "this should be an impossible path.. you were told to load the lens.. why not have merely interacting
with the council walk auto load the lenses for you?"

WHAT IS PINNED, through the real command and the real ledger (the suite's isolated database):
  * a walk of an unloaded lens exits 1 on the FIRST call, prints the lens, and leaves a COUNCIL_LENS_LOADED behind, so
    the reflection cannot be typed and accepted in one call from memory;
  * the SAME call, repeated, is accepted and emits COUNCIL_LENS_APPLIED;
  * a lens already loaded passes first time, as before;
  * could-not-look stays a warning and a pass, never a conviction;
  * the delivered text carries every methodology of the lens, so it is the card and not a summary;
  * a hand load (`mansion council --show`) records the seat that did it, not a fixed name.
"""

from __future__ import annotations

from click.testing import CliRunner

from divineos.cli import cli, council_required_commands
from divineos.core import sibling_audit_rounds
from divineos.core.council.engine import get_council_engine
from divineos.core.ledger import get_events
from divineos.core.paths import divineos_home

# Knuth's characteristic questions carry the words boundary, zero and empty; the reflection is long enough to clear the
# token floor and is not a copy of anything already applied.
REFLECTION = (
    "Through this lens I see the boundary that matters for the delivery fix: zero loads on record, one load on record, "
    "and the case where the ledger cannot be read at all. What happens at zero is the first refusal, which must hand "
    "over the card and leave a load behind. What happens with an empty record is the same as zero, and the second "
    "call is the one the existing check accepts. Both sides of the boundary are tested, not only the interior."
)
ARGS = [
    "council",
    "walk",
    "--edit",
    "edit:x.py",
    "--lens",
    "Knuth",
    "--problem",
    "the delivery fix",
]


def _loaded_events() -> list[dict]:
    return [
        e
        for e in get_events(limit=50, order="desc", event_type="COUNCIL_LENS_LOADED")
        if str((e.get("payload") or {}).get("expert_name", "")).lower() == "knuth"
    ]


def _applied_events() -> list[dict]:
    return get_events(limit=50, order="desc", event_type="COUNCIL_LENS_APPLIED")


def _walk() -> object:
    return CliRunner().invoke(cli, ARGS, input=REFLECTION)


def test_an_unloaded_lens_is_delivered_on_the_first_call() -> None:
    assert _loaded_events() == []
    result = _walk()
    assert result.exit_code == 1
    assert "run the same command again" in result.output
    assert len(_loaded_events()) == 1
    assert _applied_events() == []


def test_the_delivered_text_carries_every_methodology_of_the_lens() -> None:
    result = _walk()
    wisdom = get_council_engine().get_expert("Knuth")
    assert wisdom is not None
    for methodology in wisdom.core_methodologies:
        assert methodology.name in result.output


def test_the_same_call_repeated_is_accepted_after_the_delivery() -> None:
    first = _walk()
    assert first.exit_code == 1
    second = _walk()
    assert second.exit_code == 0, second.output
    assert "APPLIED" in second.output
    assert len(_applied_events()) == 1


def test_a_lens_already_loaded_by_hand_passes_the_first_time() -> None:
    shown = CliRunner().invoke(cli, ["mansion", "council", "--show", "knuth"])
    assert shown.exit_code == 0
    result = _walk()
    assert result.exit_code == 0, result.output
    assert len(_applied_events()) == 1


def test_could_not_look_stays_a_warning_and_a_pass(monkeypatch) -> None:
    monkeypatch.setattr(council_required_commands, "_lens_loaded_within", lambda *_: None)
    result = _walk()
    assert result.exit_code == 0, result.output
    assert "UNKNOWN" in result.output
    assert _loaded_events() == []


def test_a_hand_load_records_the_seat_that_did_it(monkeypatch) -> None:
    monkeypatch.setattr(sibling_audit_rounds, "SIBLING_HOMES", {"aria": str(divineos_home())})
    CliRunner().invoke(cli, ["mansion", "council", "--show", "knuth"])
    assert str(_loaded_events()[0].get("actor")) == "aria"
