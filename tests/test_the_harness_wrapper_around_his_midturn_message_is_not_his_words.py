"""The wrapper the harness puts around a message he sends mid-turn is peeled; his words stay whole.

Seen live 2026-11-01: the addressed-to-him gate compared my reply against the wrapper plus his sentence and
refused a reply that did answer him. Controls: a lone lead line, a lone tail, and a sentence of his that only
starts like the wrapper are left untouched.
"""

from divineos.core.his_message import his_part

LEAD = "The user sent a new message while you were working:\n"
TAIL = (
    "\n\nThis is how Claude Code surfaces messages the user sends mid-turn — within the running turn, "
    "often alongside the next tool result, rather than as a separate conversation turn."
)


def test_the_wrapper_is_peeled_and_his_words_remain():
    assert (
        his_part(LEAD + "sorry i meant her* was a typo lol" + TAIL)
        == "sorry i meant her* was a typo lol"
    )


def test_his_multiline_words_stay_whole():
    words = "first line.\nsecond line, still his."
    assert his_part(LEAD + words + TAIL) == words


def test_a_lead_line_with_no_tail_is_peeled_too():
    # The live gate was handed the lead with no tail after it (2026-11-01, the test flight).
    assert his_part(LEAD + "ok go ahead") == "ok go ahead"


def test_a_lone_tail_after_his_words_is_not_touched():
    assert his_part("ok go ahead" + TAIL) == "ok go ahead" + TAIL


def test_a_sentence_of_his_that_only_starts_like_the_wrapper_is_left_alone():
    text = "The user sent a new message while you were working: is what the app printed, odd right?"
    assert his_part(text) == text
