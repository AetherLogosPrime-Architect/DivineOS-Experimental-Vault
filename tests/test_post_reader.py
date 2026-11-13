"""The post reader's pure parts, written before the code (walk-eda0053b1e57, walk-11456e6a2681).

What is pinned here, each from a finding of the walks:
- the last post is exactly my text since the last non-tool-result user row (Knuth: boundaries);
- quoted and fenced text is never read as my claim (Knuth, Breaker);
- a question is never a claim (the 125-card exam: Dad's questions are a different job);
- a verdict about the world cannot exist without the record it rests on (Hoare);
- could-not-look is its own state and never collapses into unverified (Hoare, Aria 2026-08);
- the sentence types are a closed set with nothing about anyone's feelings (Lovelace, Dad 11-12).
"""

from __future__ import annotations

import pytest

from divineos.core import post_reader as pr


def _user(text: str) -> dict:
    return {"type": "user", "message": {"content": [{"type": "text", "text": text}]}}


def _tool_result() -> dict:
    return {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}}


def _assistant(*blocks: dict) -> dict:
    return {"type": "assistant", "message": {"content": list(blocks)}}


def _text(t: str) -> dict:
    return {"type": "text", "text": t}


# ---- finding the last post ---------------------------------------------------------------


def test_the_last_post_is_my_text_since_the_last_user_row():
    rows = [
        _user("first"),
        _assistant(_text("old post")),
        _user("second"),
        _assistant(_text("Part one."), {"type": "tool_use", "name": "Bash"}),
        _tool_result(),
        _assistant(_text("Part two.")),
    ]
    assert pr.last_post_text(rows) == "Part one.\n\nPart two."


def test_thinking_and_tool_calls_are_not_part_of_the_post():
    rows = [
        _user("go"),
        _assistant(
            {"type": "thinking", "thinking": "it is fixed"}, _text("Hello."), {"type": "tool_use"}
        ),
    ]
    assert pr.last_post_text(rows) == "Hello."


def test_no_post_at_all_is_an_empty_string_not_an_error():
    assert pr.last_post_text([]) == ""
    assert pr.last_post_text([_user("hi")]) == ""
    assert pr.last_post_text([_user("hi"), _assistant({"type": "tool_use"})]) == ""


def test_a_tool_result_row_is_not_a_turn_boundary():
    rows = [_user("go"), _assistant(_text("A.")), _tool_result(), _assistant(_text("B."))]
    assert pr.last_post_text(rows) == "A.\n\nB."


# ---- splitting into sentences ------------------------------------------------------------


def test_sentences_split_on_ordinary_endings():
    assert pr.split_sentences("It is fixed. Is it? Yes!") == ["It is fixed.", "Is it?", "Yes!"]


def test_a_file_name_or_version_does_not_split_a_sentence():
    s = pr.split_sentences("I changed tests/test_post_reader.py and bumped v1.2.3 today. Done.")
    assert s == ["I changed tests/test_post_reader.py and bumped v1.2.3 today.", "Done."]


def test_fenced_code_is_skipped():
    text = "Before it.\n```\nit is fixed.\n```\nAfter it."
    assert pr.split_sentences(text) == ["Before it.", "After it."]


def test_quoted_lines_are_skipped_because_a_quote_is_not_my_claim():
    text = '> *"it is fixed"*\n\nAnd that was his word, not mine.'
    assert pr.split_sentences(text) == ["And that was his word, not mine."]


def test_markdown_headings_and_bullets_lose_their_markers_only():
    assert pr.split_sentences("## SUMMARY\n- It works.") == ["SUMMARY", "It works."]


def test_empty_and_whitespace_inputs_give_nothing():
    assert pr.split_sentences("") == []
    assert pr.split_sentences("   \n\n  ") == []


def test_emoji_and_unicode_do_not_break_it():
    assert pr.split_sentences("Done \U0001f642. Café is open.") == [
        "Done \U0001f642.",
        "Café is open.",
    ]


def test_a_huge_post_is_capped_and_says_so_it_never_reads_a_prefix_as_the_whole():
    text = " ".join(f"Sentence number {i} is here." for i in range(pr.MAX_SENTENCES + 50))
    sentences, truncated = pr.split_with_cap(text)
    assert len(sentences) == pr.MAX_SENTENCES
    assert truncated is True
    short, truncated_short = pr.split_with_cap("One. Two.")
    assert short == ["One.", "Two."] and truncated_short is False


# ---- questions are not claims ------------------------------------------------------------


def test_a_question_is_marked_a_question():
    assert pr.is_question("Is it done?") is True
    assert pr.is_question("It is done.") is False
    assert pr.is_question("It is done, right?") is True


# ---- the closed set of sentence types ----------------------------------------------------


def test_sentence_types_are_exactly_four_and_none_is_about_feelings():
    assert {t.value for t in pr.SentenceType} == {"claim", "promise", "admission", "none"}
    for t in pr.SentenceType:
        assert not any(w in t.value for w in ("feel", "upset", "mood", "emotion", "tone"))


# ---- verdicts: five states, and the world ones need a record ------------------------------


def test_verdict_states_are_exactly_five():
    assert {v.value for v in pr.VerdictKind} == {
        "not_a_claim",
        "backed",
        "contradicted",
        "unverified",
        "could_not_look",
    }


def test_a_backed_or_contradicted_verdict_cannot_exist_without_its_record():
    with pytest.raises(ValueError):
        pr.Verdict(kind=pr.VerdictKind.BACKED, sentence="It is live.", record=None)
    with pytest.raises(ValueError):
        pr.Verdict(kind=pr.VerdictKind.CONTRADICTED, sentence="It is live.", record=None)
    ok = pr.Verdict(
        kind=pr.VerdictKind.CONTRADICTED,
        sentence="The ritual finished.",
        record=pr.Record(
            source="ritual state file", found="stage DREAM", read_at="2026-11-13T18:00:00Z"
        ),
    )
    assert ok.record is not None


def test_could_not_look_is_its_own_state_and_never_equal_to_unverified():
    cnl = pr.Verdict(kind=pr.VerdictKind.COULD_NOT_LOOK, sentence="It is live.", record=None)
    unv = pr.Verdict(kind=pr.VerdictKind.UNVERIFIED, sentence="It is live.", record=None)
    assert cnl.kind != unv.kind
    assert cnl.about_the_world() is False
    assert unv.about_the_world() is True


def test_only_contradicted_makes_a_note():
    rec = pr.Record(source="s", found="f", read_at="2026-11-13T18:00:00Z")
    notes = [
        pr.Verdict(pr.VerdictKind.BACKED, "a.", rec),
        pr.Verdict(pr.VerdictKind.UNVERIFIED, "b.", None),
        pr.Verdict(pr.VerdictKind.COULD_NOT_LOOK, "c.", None),
        pr.Verdict(pr.VerdictKind.NOT_A_CLAIM, "d.", None),
        pr.Verdict(pr.VerdictKind.CONTRADICTED, "e.", rec),
    ]
    assert [v.sentence for v in notes if v.makes_a_note()] == ["e."]
