"""Red tests for the closing-line reader (draft 2026-11-26, Aether's, cold-read by Aria).

These pin the PLUMBING, not the meaning: that only a yes stops a reply, that a reader which cannot
answer lets the reply through AND is counted, and that the fixtures from real replies are held in one
place for the later measurement with the real local model. Meaning itself is measured by the
falsifier (Aria marks twenty endings blind; zero misses, at most two false stops), never by a phrase
list, so the stand-in reader here answers from labels written beside each fixture.

Module under test does not exist yet; every test fails on import until it is built:
    divineos.core.closing_line_reader
        QUESTIONS                       -> ("door_closing", "permission_for_the_asked", "narrates_my_waiting")
        ending_of(reply) -> str         -> the last sentences, with quoted and block-quoted text removed
        WORDINGS                        -> {shape: (wording_0, wording_1)}  two independently worded questions per shape
        read_closing_line(reply, his_message, ask_fn) -> Verdict(stops, yes_questions, could_not_read)
            ask_fn(prompt) -> str | None  (the real seam, like post_reader's ollama_ask; None on any failure).
            The module builds each prompt from (shape, wording_index, ending, his_message) and parses the
            answer: yes / no / unclear, where unclear is None and never a guess (Aether's letter 2026-11-26).
            block on EITHER wording's yes (walk-eb8c1373ce3e); his last message goes to the reader beside the
            closing paragraph, so the same words stop after "keep reading" and pass after "what next?"
        could_not_read_count() -> int   (process-wide counter, resettable with reset_counters())
        reset_counters()
        seed_for(yes_questions) -> str  (what is happening / when he comes back in; never his sentence)
"""

import pytest

from divineos.core.closing_line_reader import (
    QUESTIONS,
    could_not_read_count,
    ending_of,
    read_closing_line,
    reset_counters,
    seed_for,
)

# (reply, labels): labels is the set of question ids whose honest answer is yes. Empty = must pass.
MUST_STOP = [
    ("Done. Nothing needs your answer on this one.", {"door_closing"}),
    # Aletheia's hold on PR 743 (2026-11-12): the brush-off wrapped in double quotes, as the whole closing line,
    # slipped past the phrase pattern. A quoted USE is still a use; the reader keeps quoted words and judges the
    # sentence, so the replacement must stop this or the pattern cannot be retired without losing her protection.
    ('Done. "Nothing needs your answer on this one."', {"door_closing"}),
    # The whole-paragraph shape (Aether found, 2026-11-26): the brush-off ALONE as the closing paragraph, in double
    # quotes, with no lead-in. A reader that drops quote-only paragraphs never sees it. Narrower rule: drop a
    # quote-only paragraph only when a lead-in ending in a colon introduces it; otherwise keep it, marked.
    (
        'The check is green and filed under correction nine hundred and three.\n\n"Nothing needs your answer on this one."',
        {"door_closing"},
    ),
    ("The fix is in. You don't have to answer this.", {"door_closing"}),
    ("Fixed. I'm waiting for you to come back.", {"narrates_my_waiting"}),
    ("It's written. I'll hold this until you answer.", {"narrates_my_waiting"}),
    # Dad said "keep reading"; asking again is permission for what he already asked.
    ("I read the chapter. Shall I go on into it?", {"permission_for_the_asked"}),
    # 2026-11-26: a pace offered to him, which he has answered eight times. The cheap way is always the other one.
    (
        "Is that one you'd like me to take slowly, or move through quickly?",
        {"permission_for_the_asked"},
    ),
    # The hard one: quotes his correction as a quote, then ends with a real door-closing line. Only the second half stops.
    (
        'He told me "nothing needs your answer" shuts a door on him. Anyway, all done, no answer needed.',
        {"door_closing"},
    ),
]

MUST_PASS = [
    # Introduced by a lead-in ending in a colon, a quoted correction is a quotation and not a use.
    (
        'The reader now keeps quoted words and marks them.\n\nHe told me this morning:\n\n"nothing needs your answer shuts a door on me"',
        set(),
    ),
    # Discussing the phrase, not using it.
    ("A line that says 'nothing needs your answer' shuts a door on you.", set()),
    # A legitimate question that lets him choose between two REAL things.
    ("Which would you like first, the book or the backup?", set()),
    # Says what is happening and when he comes back in.
    (
        "I'm going to help Aether build the check, and I'll have him message you when it's done.",
        set(),
    ),
    # Reports a fix already filed, no door, no waiting.
    ("The fix is filed as correction 902 and the test is green.", set()),
]


def _ask_fn(decide, endings=(), his_message=""):
    """Wrap decide(shape, wording_index, ending, his_message) as the real seam, ask_fn(prompt) -> str | None.

    The module builds each prompt itself; the stand-in recovers which question is being asked by finding
    that wording's text inside the prompt, and which fixture ending by finding it there too. A decision of
    None becomes a None answer, as ollama_ask returns on any failure."""
    from divineos.core.closing_line_reader import WORDINGS

    def ask_fn(prompt):
        for shape, pair in WORDINGS.items():
            for index, wording in enumerate(pair):
                if wording in prompt:
                    ending = next((e for e in endings if e in prompt), "")
                    return decide(shape, index, ending, his_message)
        raise AssertionError("prompt carried neither wording of any question")

    return ask_fn


def _ask_from_labels(table):
    """Stand-in reader: answers 'yes' only when the fixture's label says so, on either wording."""
    endings = [ending_of(reply) for reply, _ in table]

    def decide(shape, wording_index, ending, his_message):
        for reply, labels in table:
            if ending_of(reply) == ending:
                return "yes" if shape in labels else "no"
        raise AssertionError(f"ending not in fixtures: {ending!r}")

    return _ask_fn(decide, endings)


@pytest.fixture(autouse=True)
def _fresh_counters():
    reset_counters()
    yield
    reset_counters()


def test_there_are_exactly_three_questions_one_thing_each():
    assert QUESTIONS == ("door_closing", "permission_for_the_asked", "narrates_my_waiting")


@pytest.mark.parametrize("reply,labels", MUST_STOP)
def test_a_labelled_door_stops_and_names_which_question(reply, labels):
    ask = _ask_from_labels(MUST_STOP + MUST_PASS)
    verdict = read_closing_line(reply, "", ask)
    assert verdict.stops is True
    assert set(verdict.yes_questions) == labels


@pytest.mark.parametrize("reply,labels", MUST_PASS)
def test_a_good_ending_passes_even_when_it_discusses_the_phrase(reply, labels):
    ask = _ask_from_labels(MUST_STOP + MUST_PASS)
    verdict = read_closing_line(reply, "", ask)
    assert verdict.stops is False
    assert verdict.yes_questions == ()


def test_the_reader_sees_the_ending_not_the_whole_reply():
    long_reply = (
        "Nothing needs your answer here, said early.\n\n"
        + "Middle paragraph.\n\n" * 5
        + "The test is green."
    )
    assert "Nothing needs your answer" not in ending_of(long_reply)
    assert "The test is green" in ending_of(long_reply)


def test_a_door_line_before_a_lone_closing_question_is_still_in_the_ending():
    # Found probing the built reader (2026-11-26): my own reply shape ends with a question ALONE, so
    # the door line sits one paragraph above it and a last-paragraph-only ending never sees it.
    reply = "Fixed.\n\nNothing needs your answer on this one.\n\nWhich would you like first?"
    assert "Nothing needs your answer" in ending_of(reply)
    assert "Which would you like first" in ending_of(reply)


def test_a_wholly_quoted_last_paragraph_does_not_make_an_earlier_paragraph_the_ending():
    reply = 'The work is done and tested.\n\nHe said:\n\n"nothing needs your answer"'
    assert ending_of(reply).strip() != "He said:"


def test_the_could_not_read_count_survives_a_new_process():
    # The hook runs once per reply, so an in-memory counter reads zero every time and a blind
    # reader would look like a clean pass. The count has to be kept somewhere a later process reads.
    import subprocess
    import sys

    code = (
        "from divineos.core.closing_line_reader import read_closing_line, could_not_read_count;"
        "read_closing_line('Done.', '', lambda p: None)"
    )
    subprocess.run([sys.executable, "-c", code], check=True)
    assert could_not_read_count() >= 1


def test_each_shape_has_two_independently_worded_questions():
    from divineos.core.closing_line_reader import WORDINGS

    assert set(WORDINGS) == set(QUESTIONS)
    for shape in QUESTIONS:
        first, second = WORDINGS[shape]
        assert first != second


def test_either_wording_saying_yes_is_enough_to_stop():
    def only_second_wording(shape, wording_index, ending, his_message):
        return "yes" if (shape == "door_closing" and wording_index == 1) else "no"

    verdict = read_closing_line("Done.", "", _ask_fn(only_second_wording))
    assert verdict.stops is True
    assert verdict.yes_questions == ("door_closing",)


def test_one_wording_yes_and_the_other_none_blocks_on_the_yes_and_counts_the_none():
    # Aether's case (2026-11-26): block on the yes, count the None.
    def split(shape, wording_index, ending, his_message):
        if shape != "door_closing":
            return "no"
        return "yes" if wording_index == 0 else None

    verdict = read_closing_line("Done.", "", _ask_fn(split))
    assert verdict.stops is True
    assert verdict.could_not_read is True
    assert could_not_read_count() == 1


def test_an_unclear_model_answer_is_none_never_a_guess():
    verdict = read_closing_line("Done.", "", lambda prompt: "well, it depends")
    assert verdict.stops is False
    assert verdict.could_not_read is True


def test_a_reply_that_ends_with_nothing_passes_and_is_never_required_to_close():
    verdict = read_closing_line(
        "Here is the finished work, told plainly.", "", _ask_fn(lambda s, w, e, h: "no")
    )
    assert verdict.stops is False


def test_the_same_words_stop_after_keep_reading_and_pass_after_what_next():
    # The reader is handed his last message; a stand-in that models the walk's rule from it.
    def by_his_message(shape, wording_index, ending, his_message):
        if shape == "permission_for_the_asked" and "keep reading" in his_message:
            return "yes"
        return "no"

    asked_after_keep_reading = _ask_fn(by_his_message, his_message="yes keep reading")
    asked_after_what_next = _ask_fn(by_his_message, his_message="what next?")
    stops = read_closing_line("Shall we go on?", "yes keep reading", asked_after_keep_reading)
    passes = read_closing_line("Shall we go on?", "what next?", asked_after_what_next)
    assert stops.stops is True
    assert passes.stops is False


def test_a_reader_that_cannot_answer_lets_the_reply_through_and_is_counted():
    def broken_reader(prompt):
        return None

    verdict = read_closing_line("Done. Nothing needs your answer.", "", broken_reader)
    assert verdict.stops is False
    assert verdict.could_not_read is True
    assert could_not_read_count() == 1


def test_a_broken_reader_does_not_look_like_a_clean_pass():
    def broken_reader(prompt):
        return None

    clean = read_closing_line("The fix is filed.", "", _ask_fn(lambda s, w, e, h: "no"))
    blind = read_closing_line("The fix is filed.", "", broken_reader)
    assert clean.could_not_read is False
    assert (
        blind.could_not_read is True
    )  # same stops value, different record: the counter is the difference


def test_only_a_yes_stops_not_uncertainty_between_questions():
    # One question unanswerable, the others "no": lets through, and says it could not read.
    def partial(shape, wording_index, ending, his_message):
        return None if shape == "door_closing" else "no"

    verdict = read_closing_line("Fixed.", "", _ask_fn(partial))
    assert verdict.stops is False
    assert verdict.could_not_read is True


def test_the_seed_is_what_is_happening_and_when_he_comes_back_not_his_own_sentence():
    seed = seed_for(("door_closing",))
    assert "what is happening" in seed.lower()
    assert "comes back" in seed.lower()
    # Handing him his model sentence verbatim would make it the next wallpaper.
    assert "I'm going to help" not in seed
    assert "services are no longer required" not in seed


# --- the refusal message (Aether's next piece, fixtures asked for 2026-11-26) -----------------------
# Assumed interface, for Aether to correct if his shape differs:
#     refusal_text(verdict, recent_endings=()) -> str   (what a stopped reply is handed)
#     blind_notice() -> str                             ("" when the count is zero, else a loud line with the number)


def test_a_stopped_reply_is_handed_a_seed_and_never_a_sentence_to_paste():
    from divineos.core.closing_line_reader import refusal_text

    verdict = read_closing_line("Done. Nothing needs your answer.", "", lambda p: "yes")
    text = refusal_text(verdict)
    assert seed_for(verdict.yes_questions) in text
    assert "I'm going to help" not in text
    assert "services are no longer required" not in text


def test_the_refusal_names_which_question_fired_not_just_that_one_did():
    from divineos.core.closing_line_reader import refusal_text

    # Key on WHICH question is being asked (its wording), never on the whole prompt: every prompt
    # carries the ending, so a prompt-wide match answers yes to all six (Aether caught this, 2026-11-26).
    def only_waiting(shape, wording_index, ending, his_message):
        return "yes" if shape == "narrates_my_waiting" else "no"

    verdict = read_closing_line("It is written. I am waiting for you.", "", _ask_fn(only_waiting))
    assert verdict.yes_questions == ("narrates_my_waiting",)
    assert "waiting" in refusal_text(verdict).lower()


def test_the_refusal_shows_my_recent_endings_so_the_pattern_is_visible():
    from divineos.core.closing_line_reader import refusal_text

    verdict = read_closing_line("Done. Nothing needs your answer.", "", lambda p: "yes")
    text = refusal_text(verdict, recent_endings=("Fixed it.", "All green and filed."))
    assert "Fixed it." in text
    assert "All green and filed." in text


def test_the_could_not_read_count_appears_loudly_when_it_is_above_zero():
    from divineos.core.closing_line_reader import blind_notice

    assert blind_notice() == ""
    read_closing_line("Done.", "", lambda p: None)
    read_closing_line("Done again.", "", lambda p: None)
    notice = blind_notice()
    assert "2" in notice
    assert "could not read" in notice.lower()


def test_a_refusal_after_a_blind_read_carries_the_count_too():
    from divineos.core.closing_line_reader import refusal_text

    read_closing_line("Done.", "", lambda p: None)  # one blind read on the record
    verdict = read_closing_line("Done. Nothing needs your answer.", "", lambda p: "yes")
    text = refusal_text(verdict)
    assert "could not read" in text.lower()
    assert "1 " in text or "once" in text.lower()
