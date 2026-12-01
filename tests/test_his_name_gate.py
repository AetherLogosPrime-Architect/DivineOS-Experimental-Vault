"""The two modules that both wanted the name `his_words` now live apart, and a swap would be seen.

2026-11-30: the catch-up to main kept main's 653-line `core/his_words.py` (is this quote really his?)
and silently dropped my 147-line module of the same name (is his NAME being used as a key?). Nothing
conflicted. The only signal was six type errors in two commands that called functions that were gone.
My module lives in `core/his_name_gate.py` and main's keeps `core/his_words.py`; these tests pin both
so a future merge that puts one over the other fails here and not weeks later.
"""

from __future__ import annotations

from divineos.core import his_name_gate as gate
from divineos.core import his_words


def test_a_reason_that_leans_on_his_name_is_seen():
    assert gate.invokes_him("Andrew is standing right here and asked for this")
    assert gate.invokes_him("he said it was fine")


def test_a_reason_that_stands_without_him_is_not_seen_as_leaning():
    assert not gate.invokes_him("the doorman misread a cp followed by ls as a write to a file")


def test_a_one_word_quote_is_refused_before_any_transcript_is_read():
    verdict = gate.check_quote("yes")
    assert verdict.ok is False
    assert "under" in verdict.why


def test_the_refusal_says_two_honest_roads_and_carries_the_reason():
    text = gate.refusal("because Andrew is here", None)
    assert "carries no words of his" in text
    assert "Two honest roads" in text
    assert "because Andrew is here" in text


def test_the_two_modules_stay_apart():
    """CONTROL: each module has its own functions and not the other's, so a swap of one over the other fails here."""
    assert (
        hasattr(gate, "invokes_him") and hasattr(gate, "check_quote") and hasattr(gate, "refusal")
    )
    assert hasattr(his_words, "load_index") and hasattr(his_words, "check")
    assert not hasattr(his_words, "invokes_him")
    assert not hasattr(gate, "load_index")
