"""An id pasted with a hidden character must still find its entry, and a miss must show what was asked.

THE FAILURE, 2026-11-19. I listed 21 knowledge ids with Windows Python and fed them to
``divineos forget`` from a Git Bash loop. Every id but the last carried a trailing carriage
return, the ``LIKE`` lookup never matched, and the command answered only "No knowledge entry
matching '<id>'", which looks identical with or without the invisible character. I read it as
the command, then the install, then the database being wrong (all three untrue) before the
real cause turned up. Stripping the id made 21 of 21 succeed.

Two repairs are pinned here: the lookup tolerates stray whitespace (so the next paste works), and
a miss prints the id exactly as received, in repr form, so a hidden character is visible the first
time and nobody has to guess (Norman: the gulf of evaluation).

``_resolve_knowledge_id`` is shared by ten commands, so the repair reaches all of them.
"""

from __future__ import annotations

import click
import pytest

from divineos.cli._helpers import _resolve_knowledge_id
from divineos.core.knowledge import store_knowledge


@pytest.fixture
def kid() -> str:
    return store_knowledge(
        "PRINCIPLE",
        "A stored fact about how the id lookup treats whitespace around a pasted knowledge id.",
        confidence=0.9,
    )


def test_a_clean_id_resolves_to_itself(kid: str) -> None:
    assert _resolve_knowledge_id(kid) == kid


def test_an_id_with_a_trailing_carriage_return_resolves(kid: str) -> None:
    assert _resolve_knowledge_id(kid + "\r") == kid


def test_an_id_with_surrounding_whitespace_and_a_newline_resolves(kid: str) -> None:
    assert _resolve_knowledge_id("  " + kid + "\r\n") == kid


def test_a_partial_id_with_a_hidden_character_resolves(kid: str) -> None:
    assert _resolve_knowledge_id(kid[:8] + "\r") == kid


def test_a_miss_shows_the_id_exactly_as_it_was_received(kid: str) -> None:
    # `kid` is used only so the knowledge table exists; the id looked up is one that is not there.
    with pytest.raises(click.ClickException) as raised:
        _resolve_knowledge_id("0000deadbeef\r")
    # repr form: the carriage return is visible as \r, not an invisible gap
    assert "'0000deadbeef\\r'" in raised.value.message


def test_a_blank_id_is_still_refused() -> None:
    with pytest.raises(click.ClickException) as raised:
        _resolve_knowledge_id("  \r\n")
    assert "Please provide a knowledge ID" in raised.value.message
