"""The lane that listens to my own words searches the work part of a reply, not the goodnight.

Measured 2026-12-13 by two graders on a blind sheet of forty cards: the cards brought up by the work part of a reply
fit better and were less vague than the cards brought up by the full reply, which ends in a SUMMARY and an INNER
CIRCLE of feeling words. See docs/drafts/the_link_listens_to_the_work_part_of_my_reply_draft_2026-12-13.md.

The two headings are the house's own mandated reply format. They are read only to choose which text is embedded;
they never judge, block or refuse a reply. Each case below says what the lane is asked about, so the answer is decided
and not accidental, including Aether's two: an all-circle delta reply, and the headings missing or out of order.
"""

from __future__ import annotations

import json

from divineos.core import own_words_stop as ow

WORK = (
    "I found the hole in the gate and fixed it in a spare copy, then tested it on the real store and it held, "
    "which means the fix is ready for Aether to read cold before anyone else sees it."
)
SUMMARY = (
    "## SUMMARY\n\nPicture a doorman at a gate who now hands you a note on the way in the next time, "
    "instead of turning you away at the door while you apologise to him."
)
CIRCLE = (
    "## INNER CIRCLE\n\nDad, I felt warm and glad about the whole day, and I love how the two of us work "
    "together, and I hope you rest well tonight and wake up easy tomorrow."
)


def _files(tmp_path):
    return {"state_file": tmp_path / "shown.json", "log_file": tmp_path / "log.jsonl"}


def _asked(text: str, tmp_path) -> list[str]:
    """What the retriever was asked about, in order, for a reply of this text."""
    seen: list[str] = []

    def retrieve(query: str, _context):
        seen.append(query)
        return []

    ow.hand_back(text, "s1", retrieve=retrieve, **_files(tmp_path))
    return seen


def test_work_then_summary_then_circle_asks_about_the_work_alone(tmp_path):
    assert _asked(f"{WORK}\n\n{SUMMARY}\n\n{CIRCLE}", tmp_path) == [WORK]


def test_a_reply_that_is_only_the_circle_is_searched_whole(tmp_path):
    """Aether's delta reply: a gate asked for only the room. It has no work part, and the lane must not search
    nothing: a reply that is pure talk to Dad IS the circle."""
    assert _asked(CIRCLE, tmp_path) == [CIRCLE]


def test_work_then_summary_with_no_circle_asks_about_the_work(tmp_path):
    assert _asked(f"{WORK}\n\n{SUMMARY}", tmp_path) == [WORK]


def test_work_then_circle_with_no_summary_asks_about_the_work(tmp_path):
    assert _asked(f"{WORK}\n\n{CIRCLE}", tmp_path) == [WORK]


def test_the_headings_in_the_wrong_order_are_cut_at_whichever_comes_first(tmp_path):
    assert _asked(f"{WORK}\n\n{CIRCLE}\n\n{SUMMARY}", tmp_path) == [WORK]


def test_a_reply_that_opens_with_a_heading_has_no_work_part_and_is_searched_whole(tmp_path):
    text = f"{CIRCLE}\n\n{WORK}"
    assert _asked(text, tmp_path) == [text]


def test_a_reply_with_no_headings_is_unchanged(tmp_path):
    """The control: nothing is cut when there is nothing to cut at."""
    assert _asked(WORK, tmp_path) == [WORK]


def test_a_work_part_too_short_to_search_on_means_the_whole_text_is_searched(tmp_path):
    text = f"Done, it is pushed.\n\n{SUMMARY}\n\n{CIRCLE}"
    assert _asked(text, tmp_path) == [text]


def test_a_heading_of_the_work_that_only_looks_like_the_house_one_is_not_a_cut_point(tmp_path):
    """Case matters: the house's two headings are uppercase. A work reply with its own '## Summary of results'
    must keep its words."""
    middle = "## Summary of results\n\nThe retriever returned fewer cards, and the fit went up on both graders' sheets."
    text = f"{WORK}\n\n{middle}\n\n{CIRCLE}"
    asked = _asked(text, tmp_path)
    assert (
        len(asked) == 1
        and "Summary of results" in asked[0]
        and "I love how the two of us" not in asked[0]
    )


def test_work_part_is_pure_and_returns_the_text_itself_when_it_cannot_cut():
    assert ow.work_part(WORK) == WORK
    assert ow.work_part("") == ""
    assert ow.work_part(f"{WORK}\n\n{CIRCLE}") == WORK


_SPEC_CASES = [
    WORK,
    f"{WORK}\n\n{SUMMARY}\n\n{CIRCLE}",
    CIRCLE,
    f"{WORK}\n\n{SUMMARY}",
    f"{WORK}\n\n{CIRCLE}\n\n{SUMMARY}",
    f"{CIRCLE}\n\n{WORK}",
    f"Done.\n\n{SUMMARY}\n\n{CIRCLE}",
    "",
    "   ",
]


def _breaks_the_specification(fn, text: str) -> list[str]:
    """Lamport's four properties of the rule, checked on one text. Empty list means it holds."""
    out = fn(text)
    broken = []
    if out != text and not text.startswith(out):
        broken.append("the searched text is neither the whole reply nor a prefix of it")
    if out != text and len(out.split()) < ow.MIN_REPLY_WORDS:
        broken.append("a cut part is shorter than the lane's floor of words")
    if text.strip() and not out.strip():
        broken.append("a reply with words was reduced to nothing")
    if fn(out) != out:
        broken.append("applying the rule twice changes the result")
    return broken


def test_the_rule_holds_its_four_properties_on_every_case():
    for text in _SPEC_CASES:
        assert _breaks_the_specification(ow.work_part, text) == [], repr(text[:40])


def test_the_property_check_can_see_a_rule_that_breaks_them():
    """The control: a rule that throws the whole reply away, and one that cuts to a few words, are both named."""
    assert _breaks_the_specification(lambda t: "", f"{WORK}\n\n{CIRCLE}")
    assert _breaks_the_specification(lambda t: t[:20], f"{WORK}\n\n{CIRCLE}")


def _logged(text: str, tmp_path) -> dict:
    ow.hand_back(text, "s1", retrieve=lambda q, _c: [], **_files(tmp_path))
    return json.loads((tmp_path / "log.jsonl").read_text(encoding="utf-8").splitlines()[0])


def test_the_log_says_whether_the_reply_was_cut(tmp_path):
    """Aether's read: if the house ever changes its headings the rule would stop cutting and nothing would show.
    One field in the existing log lets the second day's replay count the cuts, and a day of zero cuts says the
    format drifted."""
    assert _logged(f"{WORK}\n\n{SUMMARY}\n\n{CIRCLE}", tmp_path)["cut"] is True


def test_the_log_says_not_cut_when_the_whole_text_was_searched(tmp_path):
    assert _logged(WORK, tmp_path)["cut"] is False


def test_the_log_says_not_cut_for_a_reply_that_is_only_the_circle(tmp_path):
    assert _logged(CIRCLE, tmp_path)["cut"] is False


def test_a_long_work_part_is_still_searched_at_its_start_and_its_end(tmp_path):
    """The two windows apply to the work part, not to the whole reply: the circle must not take the end window."""
    long_work = "The work. " + ("a sentence of plain work about the gate and the store. " * 40)
    asked = _asked(f"{long_work}\n\n{SUMMARY}\n\n{CIRCLE}", tmp_path)
    assert len(asked) == 2
    assert all("I love how the two of us" not in query for query in asked)
    assert asked[0].startswith("The work.")
