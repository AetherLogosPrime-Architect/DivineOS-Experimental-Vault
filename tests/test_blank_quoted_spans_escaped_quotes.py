"""Acceptance tests for the escaped-quote gap in blank_quoted_spans (Aria, 2026-12-05, for Aether's draft;
walk-8b221eb25cfc).

The helper blanks quoted arguments so their words are read as data. It gives up (returns None, and the caller
scans the text whole) on any backslash before a quote. That is right OUTSIDE quotes, where an escaped quote is
a literal character and pairing quotes would hide a real redirect. It is wrong INSIDE a double-quoted span,
where an escaped quote is a literal and does not end the span, so prose that mentions a push is read as one.

What already holds is pinned in test_a_quoted_arrow_is_not_a_write.py (escaped quote outside quotes, $'...',
unbalanced, a double-quoted substitution left as shell). This file adds ONLY what that file does not:

- the gap itself (strict xfail: the suite stays green until the tokeniser lands, then this flips loudly and the
  marker is deleted);
- controls that must stay green whichever way the gap closes, because they hold the safety line the read-only
  probe relies on (a real redirect after a blanked span survives; a backslash inside SINGLE quotes is literal);
- a structure check, so a "fix" that blanks everything cannot pass by deleting the text.
"""

import pytest

from divineos.core.command_parsing import blank_quoted_spans

PROSE = r'echo "he said \"git push origin main\" today"'


@pytest.mark.xfail(
    strict=True,
    reason="the gap: an escaped quote inside a double-quoted span makes the helper give up",
)
def test_escaped_quotes_inside_a_double_quoted_span_are_data():
    out = blank_quoted_spans(PROSE)
    assert out is not None
    assert "git push" not in out


@pytest.mark.xfail(
    strict=True,
    reason="the gap, and the spec-gaming guard: blanking must keep the text's length and the words outside the span",
)
def test_blanking_keeps_the_structure_not_just_deletes_the_words():
    out = blank_quoted_spans(PROSE)
    assert out is not None
    assert len(out) == len(PROSE)
    assert out.startswith("echo ")


@pytest.mark.xfail(
    strict=True,
    reason=(
        "an existing hole found 2026-12-05 in review: an apostrophe in a shell COMMENT is not a quote, but the "
        "helper pairs it with the next apostrophe on a later line and hides everything between, a write or a push"
    ),
)
def test_an_apostrophe_in_a_comment_does_not_hide_a_later_command():
    text = "echo a # it's here\ncat > out.txt # that's it"
    out = blank_quoted_spans(text)
    assert out is None or "> out.txt" in out


def test_a_real_redirect_after_a_blanked_span_survives():
    text = 'echo "say \\"hi\\"" > out.txt'
    out = blank_quoted_spans(text)
    # Either the helper still refuses (scan whole), or it blanks the span and the redirect is still visible.
    assert out is None or "> out.txt" in out


def test_a_backslash_inside_single_quotes_is_literal_so_the_redirect_after_it_is_real():
    # Schneier: in single quotes the span ends at the second quote, so the redirect that follows is real.
    text = "echo 'a\\' > out.txt '"
    out = blank_quoted_spans(text)
    assert out is None or "> out.txt" in out


def test_an_escaped_quote_inside_a_double_quoted_span_that_also_substitutes_stays_shell():
    text = 'echo "he said \\"hi\\" $(echo x > f)"'
    out = blank_quoted_spans(text)
    assert out is None or "echo x > f" in out
