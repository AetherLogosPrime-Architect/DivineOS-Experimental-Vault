"""secret_shapes_in and secret_spans_in: the redactor's pattern list, read without rewriting anything.

The vault scan (docs/drafts/a_vault_push_looks_at_what_it_carries_draft_2026-11-30.md, walk-bdb38eef4335) needs to
know WHICH credential shapes a piece of text matches, and where, without the text being changed and without the
matched value leaving the function. Every planted value is built from parts at test time, so no credential-shaped
literal sits in this file for the scan itself to find (and a test below proves that).

Words matter here (Wittgenstein, in the walk): these functions say SHAPES. A hit is a shape present in a text; a
fixture is a shape, not a secret. An empty list means only that no LISTED shape matched, never that the text is safe.
"""

from pathlib import Path

import pytest

from divineos.core import secret_redactor
from divineos.core.secret_redactor import secret_shapes_in, secret_spans_in


def _plant(name: str) -> str:
    """A fake value of the shape named, built from parts."""
    table = {
        "anthropic-api-key": "sk-" + "ant-" + "A" * 24,
        "openai-api-key": "sk-" + "B" * 24,
        "aws-access-key": "AK" + "IA" + "C" * 16,
        "google-api-key": "AI" + "za" + "d" * 35,
        "github-token": "gh" + "p_" + "e" * 36,
        "github-pat-fg": "github" + "_pat_" + "F" * 82,
        "gitlab-pat": "gl" + "pat-" + "g" * 20,
        "slack-token": "xo" + "xb-" + "h" * 12,
        "bearer-token": "Bear" + "er " + "i" * 26,
        "stripe-live-key": "sk_" + "live_" + "J" * 26,
        "stripe-test-key": "sk_" + "test_" + "K" * 26,
        "huggingface-token": "h" + "f_" + "l" * 36,
        "url-embedded-credential": "https://user:" + "pass" + "@example.invalid",
        "pem-private-key": "-----BEGIN RSA "
        + "PRIVATE KEY-----\nabc\n-----END RSA PRIVATE KEY-----",
    }
    return table[name]


_ALL_NAMES = {n for n, _ in secret_redactor._SECRET_PATTERNS} | {"pem-private-key"}


def test_every_pattern_in_the_redactors_list_has_a_plant_here():
    # a ratchet: a pattern added to the redactor without a test plant fails this, so the list and the tests
    # cannot drift apart
    for name in _ALL_NAMES:
        assert _plant(name), name


def test_characterization_what_the_redactor_does_today_for_each_planted_shape():
    # Feathers, in the walk: pin what _scan_string does NOW, before anything is added beside it, so a change to
    # redaction fails loudly. Each planted value is replaced and its name is among those fired.
    for name in _ALL_NAMES:
        planted = _plant(name)
        redacted, fired = secret_redactor._scan_string("before " + planted + " after")
        assert name in fired, (name, fired)
        assert planted not in redacted, name


def test_each_planted_shape_is_named():
    for name in _ALL_NAMES:
        found = secret_shapes_in("before " + _plant(name) + " after")
        assert name in found, (name, found)


def test_the_return_is_names_only_and_holds_no_part_of_the_value():
    text = "x " + _plant("github-token") + " y"
    found = secret_shapes_in(text)
    assert found and all(isinstance(n, str) for n in found)
    joined = " ".join(found)
    assert "gh" + "p_" not in joined and "e" * 10 not in joined


def test_ordinary_prose_and_empty_text_name_nothing():
    assert secret_shapes_in("") == []
    assert secret_shapes_in("The vault takes anything, unfinished and untested.") == []
    assert secret_shapes_in("sk-short and AKIA123 are too short to be shapes") == []


def test_text_that_is_not_text_raises_and_is_never_an_empty_list():
    # Hoare: found-nothing is []; could-not-look is an error, never the same value
    # The language raises TypeError for non-text by itself, so a hollowed guard survived the bare check (found by
    # hollowing it once). The guard's own words are what is pinned: the message names what was given.
    for bad in (None, 123, b"bytes", ["a list"]):
        with pytest.raises(TypeError, match="reads text, not"):
            secret_shapes_in(bad)  # type: ignore[arg-type]
        with pytest.raises(TypeError, match="reads text, not"):
            secret_spans_in(bad)  # type: ignore[arg-type]


def test_spans_point_at_the_planted_value_and_hold_no_text():
    prefix = "token is "
    planted = _plant("aws-access-key")
    text = prefix + planted + " end"
    spans = secret_spans_in(text)
    hit = [s for s in spans if s[0] == "aws-access-key"]
    assert hit
    name, start, end = hit[0]
    assert text[start:end] == planted
    assert all(isinstance(part, (str, int)) for s in spans for part in s)


def test_the_text_is_never_changed_and_the_redactor_still_redacts():
    text = "key " + _plant("github-token")
    secret_shapes_in(text)
    secret_spans_in(text)
    assert text == "key " + _plant("github-token")
    redacted, fired = secret_redactor._scan_string(text)
    assert "gh" + "p_" not in redacted and "github-token" in fired


def test_two_shapes_in_one_text_are_both_named():
    text = _plant("aws-access-key") + "\n" + _plant("slack-token")
    found = secret_shapes_in(text)
    assert "aws-access-key" in found and "slack-token" in found


def test_a_pem_block_is_named_and_its_span_covers_the_whole_block():
    block = _plant("pem-private-key")
    text = "a\n" + block + "\nb"
    spans = [s for s in secret_spans_in(text) if s[0] == "pem-private-key"]
    assert spans
    _, start, end = spans[0]
    assert text[start:end] == block


def test_the_pem_span_matches_what_the_redactor_replaces():
    # the two pairing rules (the redactor's and the span reader's) must not drift: what the redactor replaces is
    # what the span covers
    block = _plant("pem-private-key")
    text = "head\n" + block + "\ntail"
    redacted, _ = secret_redactor._redact_pem(text)
    spans = [s for s in secret_spans_in(text) if s[0] == "pem-private-key"]
    _, start, end = spans[0]
    assert text[:start] + secret_redactor._make_marker("pem-private-key") + text[end:] == redacted


def test_an_unterminated_pem_header_is_named_as_truncated():
    text = "x -----BEGIN RSA " + "PRIVATE KEY-----\nabc"
    assert "pem-private-key-truncated" in secret_shapes_in(text)


def test_this_test_file_names_no_shape_so_the_scan_does_not_trip_on_its_own_tests():
    # Hofstadter, in the walk: the scan will read its own tests
    own = Path(__file__).read_text(encoding="utf-8")
    assert secret_shapes_in(own) == []


def test_the_file_that_defines_the_shapes_names_exactly_one_shape_its_own_comment():
    # Hofstadter, file-bound walk, and the loop bit back: I expected the file that defines the shapes to trip none,
    # and it trips one. A comment there explains the URL shape with a written-out example (scheme, then user, then
    # password, then the at-sign, run together), which IS that shape. So the scan will name secret_redactor.py,
    # and a reader should know why. This pins it as the ONLY shape the file carries, so a real new hit in this
    # file would fail here instead of hiding beside the known one. (The first draft of this very comment quoted
    # the example whole and tripped the shape in THIS file: the loop bit twice.)
    source = Path(secret_redactor.__file__).read_text(encoding="utf-8")
    assert secret_shapes_in(source) == ["url-embedded-credential"]


def test_a_flood_of_shape_prefixes_finishes_fast():
    # Lovelace, file-bound walk: reuse by something it was not built for. This redactor has gone quadratic twice
    # on exactly this kind of input, so the span reader must stay linear in practice.
    import time

    flood = ("sk-" + "-" * 3 + "\n") * 100_000 + "-----BEGIN RSA " + "PRIVATE KEY-----\n" * 20_000
    started = time.perf_counter()
    secret_spans_in(flood)
    assert time.perf_counter() - started < 5.0


def test_redaction_leaves_an_email_and_a_phone_number_alone():
    # Wayne, file-bound walk: the personal shapes are counted by the scan's script and must never become
    # something the redactor rewrites in every payload
    text = "write to someone@example.invalid or call 555-123-4567"
    assert secret_redactor._scan_string(text) == (text, [])
    assert secret_shapes_in(text) == []
