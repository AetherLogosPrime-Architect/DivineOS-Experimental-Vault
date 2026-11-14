"""The scoreboard for the memory link: a lesson counts only if it ARRIVES, a failed look is never a clean zero.

Written first (2026-11-11, walk-986cf25d9e65): the plan needs a baseline before any change to how the link
matches. These tests pin the three ways such a measure goes quietly wrong: counting a pass as an arrival,
reading a failed lookup as 'nothing matched', and an instrument that cannot fail.
"""

from __future__ import annotations

from divineos.core import link_scoreboard as sb

CONTENT = {
    "k-plate": "My own words: off your plate. Dad does not mind work, only work that resets every day.",
    "k-sand": "That is sand, not castle. The lesson standing and changing what I do is the win.",
    "k-noise": "Poker table notes: the river card came and the pot went to the short stack.",
}


def _explain_factory(rows_by_sentence):
    def explain(sentence: str):
        return rows_by_sentence[sentence]

    return explain


def _row(item_id: str, passed: bool, surfaced: bool, rank: float = 0.5):
    return {"id": item_id, "passed": passed, "surfaced": surfaced, "rank": rank}


def test_a_lesson_that_arrives_is_a_hit() -> None:
    cases = [{"sentence": "s1", "expect": ["work that resets"], "kind": "positive"}]
    explain = _explain_factory({"s1": [_row("k-plate", True, True)]})
    report = sb.score_cases(cases, explain, CONTENT.get)
    assert (report.hits, report.misses, report.could_not_look) == (1, 0, 0)


def test_a_lesson_that_only_passes_the_bar_is_not_an_arrival() -> None:
    # The live link keeps only the top few across sources; a pass that is not shown never reached the turn.
    cases = [{"sentence": "s1", "expect": ["work that resets"], "kind": "positive"}]
    explain = _explain_factory({"s1": [_row("k-plate", True, False), _row("k-noise", True, True)]})
    report = sb.score_cases(cases, explain, CONTENT.get)
    assert (report.hits, report.misses) == (0, 1)
    assert report.details[0]["passed_not_shown"] is True


def test_an_impossible_expectation_is_a_miss_so_the_instrument_can_fail() -> None:
    cases = [{"sentence": "s1", "expect": ["a phrase present in no lesson"], "kind": "positive"}]
    explain = _explain_factory({"s1": [_row("k-plate", True, True), _row("k-sand", True, True)]})
    report = sb.score_cases(cases, explain, CONTENT.get)
    assert report.hits == 0 and report.misses == 1


def test_a_negative_case_counts_a_false_arrival_when_a_known_lesson_surfaces() -> None:
    # A known lesson is one some case in the file names; both are named here, so k-sand is known.
    cases = [
        {"sentence": "s1", "expect": ["work that resets"], "kind": "positive"},
        {"sentence": "s2", "expect": ["sand, not castle"], "kind": "positive"},
        {"sentence": "weather", "expect": [], "kind": "negative"},
    ]
    explain = _explain_factory(
        {
            "s1": [_row("k-plate", True, True)],
            "s2": [_row("k-sand", True, True)],
            "weather": [_row("k-sand", True, True)],
        }
    )
    report = sb.score_cases(cases, explain, CONTENT.get)
    assert report.false_arrivals == 1 and report.negatives == 1


def test_a_negative_case_with_nothing_surfaced_is_clean() -> None:
    cases = [
        {"sentence": "s1", "expect": ["work that resets"], "kind": "positive"},
        {"sentence": "weather", "expect": [], "kind": "negative"},
    ]
    explain = _explain_factory({"s1": [_row("k-plate", True, True)], "weather": []})
    report = sb.score_cases(cases, explain, CONTENT.get)
    assert report.false_arrivals == 0 and report.could_not_look == 0


def test_a_failed_lookup_is_never_a_miss_and_never_a_clean_negative() -> None:
    cases = [
        {"sentence": "pos", "expect": ["work that resets"], "kind": "positive"},
        {"sentence": "neg", "expect": [], "kind": "negative"},
    ]

    def explain(sentence: str):
        raise RuntimeError("the turn's words could not be turned into a vector")

    report = sb.score_cases(cases, explain, CONTENT.get)
    assert report.could_not_look == 2
    assert (report.hits, report.misses, report.false_arrivals) == (0, 0, 0)
    assert report.ok is False


def test_the_case_file_hash_is_stable_and_moves_when_a_sentence_moves() -> None:
    a = [{"sentence": "one", "expect": ["x"], "kind": "positive"}]
    b = [{"sentence": "one", "expect": ["x"], "kind": "positive"}]
    c = [{"sentence": "two", "expect": ["x"], "kind": "positive"}]
    assert sb.case_file_hash(a) == sb.case_file_hash(b)
    assert sb.case_file_hash(a) != sb.case_file_hash(c)


def test_rate_is_over_the_cases_that_could_be_looked_at() -> None:
    cases = [
        {"sentence": "s1", "expect": ["work that resets"], "kind": "positive"},
        {"sentence": "s2", "expect": ["sand, not castle"], "kind": "positive"},
    ]
    explain = _explain_factory(
        {"s1": [_row("k-plate", True, True)], "s2": [_row("k-noise", True, True)]}
    )
    report = sb.score_cases(cases, explain, CONTENT.get)
    assert report.hit_rate == 0.5


def test_an_expectation_too_short_to_mean_anything_is_refused() -> None:
    # The cheapest way to pass an exam is a vague answer key. A two-letter expectation matches nearly any text.
    cases = [{"sentence": "s1", "expect": ["to"], "kind": "positive"}]
    explain = _explain_factory({"s1": [_row("k-plate", True, True)]})
    try:
        sb.score_cases(cases, explain, CONTENT.get)
    except sb.ScoreboardCaseError as exc:
        assert "too short" in str(exc)
    else:
        raise AssertionError("a vague expectation was accepted")


def test_a_positive_case_with_no_expectation_is_refused() -> None:
    cases = [{"sentence": "s1", "expect": [], "kind": "positive"}]
    explain = _explain_factory({"s1": [_row("k-plate", True, True)]})
    try:
        sb.score_cases(cases, explain, CONTENT.get)
    except sb.ScoreboardCaseError:
        return
    raise AssertionError("a positive case with nothing to find was accepted")


def _stub_live_edges(monkeypatch, lane, cache):
    from divineos.core import light_embedder, memory_linkage_retriever

    monkeypatch.setattr(light_embedder, "available", lambda: (True, ""))
    monkeypatch.setattr(memory_linkage_retriever, "_ensure_cache", lambda: None)
    monkeypatch.setattr(memory_linkage_retriever, "lane_state", lambda: lane)
    monkeypatch.setattr(memory_linkage_retriever, "_EMBEDDING_CACHE", cache)


def test_live_run_refuses_an_unreadable_drawer_instead_of_scoring_it_as_all_misses(
    monkeypatch,
) -> None:
    # An unreadable drawer empties the search, and ten misses in a row would read as a result.
    _stub_live_edges(monkeypatch, {"drawer_error": "OperationalError: locked", "missing": 0}, {})
    cases = [{"sentence": "s1", "expect": ["work that resets"], "kind": "positive"}]
    try:
        sb.run_live(cases)
    except RuntimeError as exc:
        assert "drawer" in str(exc)
    else:
        raise AssertionError("a broken drawer was scored")


def test_live_run_refuses_when_nothing_is_searchable(monkeypatch) -> None:
    _stub_live_edges(monkeypatch, {"drawer_error": None, "missing": 0}, {})
    cases = [{"sentence": "s1", "expect": ["work that resets"], "kind": "positive"}]
    try:
        sb.run_live(cases)
    except RuntimeError as exc:
        assert "nothing" in str(exc)
    else:
        raise AssertionError("an empty search was scored")


def test_live_run_refuses_a_half_broken_house_where_only_the_knowledge_lane_is_empty(
    monkeypatch,
) -> None:
    # Dekker: success hiding degradation. Another lane loaded, the lessons' lane did not.
    from types import SimpleNamespace

    other = SimpleNamespace(id="l-1", content="a letter that loaded fine")
    _stub_live_edges(
        monkeypatch, {"drawer_error": None, "missing": 0}, {"letters": [other], "knowledge": []}
    )
    cases = [{"sentence": "s1", "expect": ["work that resets"], "kind": "positive"}]
    try:
        sb.run_live(cases)
    except RuntimeError as exc:
        assert "knowledge" in str(exc)
    else:
        raise AssertionError("a house with no lessons loaded was scored")


def test_the_refusals_say_what_to_do_next_in_plain_words(monkeypatch) -> None:
    _stub_live_edges(monkeypatch, {"drawer_error": "OperationalError: locked", "missing": 0}, {})
    cases = [{"sentence": "s1", "expect": ["work that resets"], "kind": "positive"}]
    try:
        sb.run_live(cases)
    except RuntimeError as exc:
        assert "divineos linkage status" in str(exc)
    else:
        raise AssertionError("an unreadable drawer was scored")
    _stub_live_edges(monkeypatch, {"drawer_error": None, "missing": 0}, {})
    try:
        sb.run_live(cases)
    except RuntimeError as exc:
        assert "divineos linkage warm" in str(exc)
    else:
        raise AssertionError("an empty search was scored")


def test_a_sentence_stored_verbatim_is_flagged_so_a_memorized_hit_is_not_read_as_matching() -> None:
    # Godel: the exam is graded by the store it searches, and some test sentences sit in it word for word.
    cases = [
        {
            "sentence": "let me handle that so you can rest",
            "expect": ["work that resets"],
            "kind": "positive",
        },
        {
            "sentence": "a sentence stored nowhere at all",
            "expect": ["sand, not castle"],
            "kind": "positive",
        },
    ]
    explain = _explain_factory(
        {
            "let me handle that so you can rest": [_row("k-plate", True, True)],
            "a sentence stored nowhere at all": [_row("k-sand", True, True)],
        }
    )
    stored = ["Wrong frame: Let me handle that so you can rest, I will take this off your plate."]
    report = sb.score_cases(cases, explain, CONTENT.get, stored_texts=stored)
    assert report.details[0]["verbatim_in_store"] is True
    assert report.details[1]["verbatim_in_store"] is False


# ---- The tail-recall probe: the exam nobody writes (plan: docs/drafts/the_link_matches_the_lesson_...) ------------------
# For each long entry, a sentence from its start (the control) and one from past the cutoff, asked in the entry's own
# words. If the tail comes back far less often than the head, the matcher is not reading the tail.

HEAD_SENTENCE = "This opening sentence of the lesson has plenty of words to be a fair question."
TAIL_SENTENCE = (
    "Only this late sentence carries the unique idea about hippopotamus rivers at midnight."
)
LONG_ENTRY = HEAD_SENTENCE + " " + "padding words. " * 120 + TAIL_SENTENCE


def test_the_probe_takes_one_sentence_from_the_start_and_one_from_past_the_cutoff() -> None:
    cases, skipped = sb.sample_probe_cases([("k-long", LONG_ENTRY)])
    assert skipped == 0 and len(cases) == 1
    assert cases[0]["id"] == "k-long"
    assert cases[0]["head"] == HEAD_SENTENCE and cases[0]["tail"] == TAIL_SENTENCE


def test_an_entry_too_short_to_have_a_tail_is_skipped_and_counted() -> None:
    cases, skipped = sb.sample_probe_cases([("k-short", HEAD_SENTENCE + " " + TAIL_SENTENCE)])
    assert cases == [] and skipped == 1


def test_a_long_entry_with_no_usable_sentence_past_the_cutoff_is_skipped_and_counted() -> None:
    cases, skipped = sb.sample_probe_cases(
        [("k-pad", HEAD_SENTENCE + " " + "padding words. " * 200)]
    )
    assert cases == [] and skipped == 1


def test_the_probe_sampling_is_repeatable() -> None:
    entries = [("k-a", LONG_ENTRY), ("k-b", LONG_ENTRY.replace("hippopotamus", "walrus"))]
    assert sb.sample_probe_cases(entries) == sb.sample_probe_cases(entries)


def test_the_probe_counts_an_arrival_only_when_the_entry_is_among_those_shown() -> None:
    def explain(sentence: str):
        if sentence == HEAD_SENTENCE:
            return [_row("k-long", True, True)]  # head comes back
        return [_row("k-long", True, False)]  # tail cleared the bar but was not shown

    report = sb.run_probe([("k-long", LONG_ENTRY)], explain)
    assert (report.entries, report.head_hits, report.tail_hits) == (1, 1, 0)


def test_a_failed_lookup_in_the_probe_is_counted_apart_and_drops_the_pair() -> None:
    def explain(sentence: str):
        raise RuntimeError("could not be turned into a vector")

    report = sb.run_probe([("k-long", LONG_ENTRY)], explain)
    assert report.could_not_look == 1 and report.entries == 0
    assert (report.head_hits, report.tail_hits) == (0, 0) and report.ok is False


def test_wilson_interval_says_how_little_ten_questions_know() -> None:
    low, high = sb.wilson(9, 10)
    assert 0.55 < low < 0.65 and 0.95 < high < 1.0  # a 9 of 10 could honestly be a 6 of 10
    low100, high100 = sb.wilson(90, 100)
    assert (high100 - low100) < (high - low) / 2  # a hundred questions narrows it a lot
    assert sb.wilson(0, 0) is None


def test_an_expectation_that_is_a_piece_of_its_own_sentence_is_refused() -> None:
    # Schneier: the cheapest break. Any stored copy of the sentence would then be an automatic hit.
    cases = [
        {
            "sentence": "I will take this off your plate so you do not have to carry it",
            "expect": ["off your plate so you do not"],
            "kind": "positive",
        }
    ]
    explain = _explain_factory({cases[0]["sentence"]: [_row("k-plate", True, True)]})
    try:
        sb.score_cases(cases, explain, CONTENT.get)
    except sb.ScoreboardCaseError as exc:
        assert "its own sentence" in str(exc)
    else:
        raise AssertionError("a self-answering expectation was accepted")
