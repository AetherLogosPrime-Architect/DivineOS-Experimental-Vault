"""A card that is already in my context is offered once, until a compaction empties the context.

Dad, 2026-12-13, 5:44 PM and 7:31 PM: what matters more than the size of a link message is that it does not keep
repeating while it is already in my context; "22x 180 and it not even helping is waste where a 4k char message could
be". Measured the same day on my seat: 574 arrivals, 204 of them repeats (36 percent), one note 26 times. Draft:
docs/drafts/the_link_never_re_offers_what_is_in_context_and_prints_enough_to_read_alone_draft_2026-12-13.md
(section SLICE 1 DECIDED); walk-05f6be3c2904.

The ledger is one small file per session beside the init markers (`~/.divineos/session_init/<key>.link_shown.json`), and
the hook that already clears those markers at every compaction clears it too: so no counter of compactions exists to
drift. A new session has a new key, so it never inherits the last one's list (Aria's first hole).

The retriever is stubbed with FIXED lists on purpose (Turing, on the walk): only the ledger can explain why a card
that came back from the retriever is absent on the second turn.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import link_shown_ledger as ledger
from divineos.core import memory_linkage as ml
from divineos.core import memory_linkage_retriever as retriever
from divineos.core.memory_linkage import MemoryLinkagePayload


def _card(i: int, source: str = "correction", body: str | None = None) -> MemoryLinkagePayload:
    return MemoryLinkagePayload(
        source=source,
        id=f"{source}-{i}",
        tier="constraint",
        similarity=0.9 - i * 0.01,
        recency_days=1,
        importance_score=0.5,
        composite_rank=1.0 - i * 0.01,
        title=f"card {i}",
        content=body
        if body is not None
        else f"This is the whole text of card number {i}, long enough to tell apart from the others.",
        matched_reason="test",
    )


@pytest.fixture(autouse=True)
def _a_clean_ledger_folder(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_SESSION_INIT_DIR", str(tmp_path / "session_init"))
    monkeypatch.setattr(retriever, "lane_state", lambda: {})


def _turn(monkeypatch, cards, session_id="sess-A", prompt="anything"):
    monkeypatch.setattr(ml, "retrieve_for_context", lambda prompt, recent=None: list(cards))
    return ml.compose_block(prompt, None, session_id=session_id)


def test_a_card_printed_once_is_not_offered_again_in_the_same_session(monkeypatch):
    first = _turn(monkeypatch, [_card(1), _card(2), _card(3)])
    assert "card number 1" in first.text and "card number 3" in first.text
    second = _turn(monkeypatch, [_card(1), _card(2), _card(3)])
    assert "card number 1" not in second.text
    assert "card number 2" not in second.text


def test_a_suppressed_card_is_replaced_by_the_next_ranked_one(monkeypatch):
    _turn(monkeypatch, [_card(1), _card(2), _card(3)])
    second = _turn(monkeypatch, [_card(1), _card(2), _card(3), _card(4), _card(5)])
    assert "card number 4" in second.text and "card number 5" in second.text
    assert "card number 1" not in second.text


def test_only_what_was_printed_is_recorded_so_a_card_past_the_limit_can_still_arrive(monkeypatch):
    _turn(
        monkeypatch, [_card(1), _card(2), _card(3), _card(4)]
    )  # card 4 is past the three-card limit
    second = _turn(monkeypatch, [_card(4)])
    assert "card number 4" in second.text


def test_a_new_session_does_not_inherit_the_last_ones_list(monkeypatch):
    """Aria's first hole: keying by compaction alone would suppress cards a fresh context has never seen."""
    _turn(monkeypatch, [_card(1)], session_id="sess-A")
    other = _turn(monkeypatch, [_card(1)], session_id="sess-B")
    assert "card number 1" in other.text


def test_no_session_key_behaves_exactly_as_before(monkeypatch):
    first = _turn(monkeypatch, [_card(1)], session_id=None)
    second = _turn(monkeypatch, [_card(1)], session_id=None)
    assert "card number 1" in first.text and "card number 1" in second.text


# The check that the REAL compaction hook deletes the ledger file lives beside the hook's other test, with its proven
# bash finder: tests/test_the_once_per_session_init_reruns_after_a_compaction.py
# (test_a_compaction_also_clears_this_sessions_memory_link_ledger). It is not repeated here.


def test_after_a_compaction_the_card_comes_back(monkeypatch):
    _turn(monkeypatch, [_card(1)], session_id="sess-X")
    ledger.clear("sess-X")  # what the hook does to the file
    again = _turn(monkeypatch, [_card(1)], session_id="sess-X")
    assert "card number 1" in again.text


def test_an_unreadable_ledger_shows_everything_and_says_so(monkeypatch):
    _turn(monkeypatch, [_card(1)], session_id="sess-bad")
    ledger.ledger_path("sess-bad").write_text("{ this is not json", encoding="utf-8")
    again = _turn(monkeypatch, [_card(1)], session_id="sess-bad")
    assert "card number 1" in again.text  # fail open
    assert "could not tell what is already in context" in again.text  # and say so


def test_when_everything_is_already_in_context_the_heading_does_not_print(monkeypatch):
    _turn(monkeypatch, [_card(1), _card(2)])
    second = _turn(monkeypatch, [_card(1), _card(2)])
    assert "THE PAST ON THIS" not in second.text


def test_three_empty_turns_running_say_so_in_one_line(monkeypatch):
    """A silent empty block reads like a quiet day. The third turn in a row says what happened."""
    _turn(monkeypatch, [_card(1)])
    one = _turn(monkeypatch, [_card(1)])
    two = _turn(monkeypatch, [_card(1)])
    three = _turn(monkeypatch, [_card(1)])
    assert "already in my context" not in one.text and "already in my context" not in two.text
    assert "already in my context" in three.text
    assert len(three.text.strip().splitlines()) == 1


def test_a_turn_with_no_cards_at_all_is_not_a_suppressed_turn(monkeypatch):
    """Knuth, on the walk: zero found is not zero shown because of the ledger; it must not feed the streak."""
    for _ in range(5):
        block = _turn(monkeypatch, [])
        assert "already in my context" not in block.text


def test_a_card_with_the_same_text_under_another_id_is_the_same_card(monkeypatch):
    """One key function for every lane: source, path and the opening of the text, never the id."""
    a = _card(1, body="The same words, filed twice under two ids. " * 4)
    b = MemoryLinkagePayload(**{**a.__dict__, "id": "correction-999"})
    assert ledger.card_key(a) == ledger.card_key(b)
    _turn(monkeypatch, [a])
    again = _turn(monkeypatch, [b])
    assert "The same words" not in again.text


def test_the_key_tells_two_different_cards_apart_and_survives_an_empty_body():
    assert ledger.card_key(_card(1)) != ledger.card_key(_card(2))
    assert ledger.card_key(_card(1, source="wall")) != ledger.card_key(
        _card(1, source="correction")
    )
    assert ledger.card_key(
        _card(1, body="")
    )  # Knuth: an empty body must not crash and must give a key


def test_the_ledger_file_is_one_small_file_per_session_and_never_grows_without_bound():
    for i in range(ledger.MAX_KEYS + 40):
        ledger.record("sess-big", [f"key-{i}"])
    data = json.loads(ledger.ledger_path("sess-big").read_text(encoding="utf-8"))
    assert len(data["keys"]) <= ledger.MAX_KEYS
    assert f"key-{ledger.MAX_KEYS + 39}" in data["keys"]  # the newest survive


def test_a_write_that_fails_never_costs_the_turn_and_says_so(monkeypatch):
    """Carmack, on the walk: a write can fail on this machine (something holds the file). The cards still show."""

    def boom(key, card_keys):
        raise PermissionError("held by something else")

    monkeypatch.setattr(ledger, "record", boom)
    block = _turn(monkeypatch, [_card(1)])
    assert "card number 1" in block.text
    assert "could not save what was shown" in block.text


def test_the_turn_that_found_the_file_unreadable_repairs_it_and_the_next_turn_is_quiet(monkeypatch):
    """Hoare, on the walk: the repair must not hide the failure (the unreadable turn said so) and must not repeat it."""
    _turn(monkeypatch, [_card(1)], session_id="sess-fix")
    ledger.ledger_path("sess-fix").write_text("{ broken", encoding="utf-8")
    said = _turn(monkeypatch, [_card(1)], session_id="sess-fix")
    assert "could not tell what is already in context" in said.text
    next_turn = _turn(monkeypatch, [_card(1), _card(2)], session_id="sess-fix")
    assert "could not tell" not in next_turn.text
    assert "card number 1" not in next_turn.text and "card number 2" in next_turn.text


def test_a_session_key_that_could_not_be_a_file_name_is_no_key():
    """Knuth, on the walk: a path separator or a double dot must never reach the file system."""
    for bad in ("../escape", "a/b", "a\\b", "x..y"):
        assert ledger.session_key({"session_id": bad}) is None


def test_the_session_key_is_the_one_the_compaction_hook_uses():
    """The hook keys by session_id (first 40 characters), else a hash of the transcript path (first 12). The two must
    agree or the hook deletes a file this code never wrote."""
    assert ledger.session_key({"session_id": "abc"}) == "abc"
    assert ledger.session_key({"session_id": "x" * 60}) == "x" * 40
    assert len(ledger.session_key({"transcript_path": "C:/some/transcript.jsonl"})) == 12
    assert ledger.session_key({}) is None
