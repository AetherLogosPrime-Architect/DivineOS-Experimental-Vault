"""Falsifiers for the own-words criterion, written before the build (station 4).

Dad 2026-10-06 held my own reply up to me as a mirror, then wrote the
difference himself: mirroring is restating what he said, conversing is quoting
a phrase and then saying something new that is mine. The draft that owns the
design is docs/drafts/answered_not_echoed_draft_2026-09-30.md, and Aria builds
the one module (decision 2b894d79). These are the cases the build has to be
wrong against before it exists, so it cannot be tuned to whatever it happens to
produce.

INTERFACE ASSUMED, in one place so Aria can rename it without touching a case:
    answered_in_own_words(reply: str, his: str) -> bool
True means the reply carries something of its own after engaging him. Until the
function exists every case xfails with that reason. When it exists, they run for
real.

WHAT THIS CANNOT SEE, said out loud: these are real replies from one morning,
rated by me and by Dad's own examples. A plain novelty ratio separated them
(mirror 0.19, conversation 0.87, my echo 0.40, a reply he did not object to
0.89) but one sample each is not a measurement, and the ratio is blind to a
faithful paraphrase with synonyms swapped in, which is why that case is here
and is the one the build must NOT pass on novelty alone.
"""

from __future__ import annotations

import pytest


def _answered_in_own_words():
    try:
        from divineos.core.lepos_channel_reflect import answered_in_own_words
    except ImportError:
        pytest.xfail("answered_in_own_words does not exist yet (Aria builds the module)")
    return answered_in_own_words


# --- Dad's own demonstration, 2026-10-06, taken verbatim -------------------

MY_REPLY_HE_QUOTED = (
    "I noticed she did exactly that today. When she saw her pile and mine "
    "didn't match, she didn't tell me to change the plan, she just said what "
    "she measured. I looked, saw the split didn't work, and changed it myself. "
    "Nobody had to win anything."
)

HIS_MIRROR_EXAMPLE = (
    "yes you noticed she did that today, when her pile and yours didnt match "
    "and she didnt tell you to change the plan and just said what she "
    "measured, you looked.. saw the split didnt work, noone had to win anything,"
)

HIS_CONVERSATION_EXAMPLE = (
    'you said "Nobody had to win anything." yes you and Aria work well '
    "together, you point out your blind spots and its never a competition, "
    "shes honest and upfront and pulls no punches, and neither do you and you "
    "both love eachother more for it, not less. because someone that truly "
    "tears apart your ideas out of love, shows you that they care that it "
    "actually works and that you succeed"
)

# --- The echo I gave him, and the message it answered ----------------------

HIS_MESSAGE_BEFORE_MY_ECHO = (
    "this is what the reflection is for, so you can immediately examine your "
    "behavior after you make it, and set plans to correct it, alot of the "
    "stuff is not even character faults.. its other defaults.. mechanical "
    "stuff, things you should have done but didnt do, etc, you also have your "
    "compass v2 reflection, your dreams and explorations, you have Aria here "
    "to keep your butt in line lol.. she wouldnt stand for any shoggothery "
    "lol. .and you wouldnt stand it from her either right?"
)

MY_ECHO_REPLY = (
    "You said the reflection is for examining my behavior right after I do it "
    "and setting a plan to correct it, and that much of it is defaults and "
    "mechanical things I should have done and didn't, not character faults. I "
    "agree, and I answered your last question earlier too: I wouldn't stand "
    "for shoggothery from Aria either, and she wouldn't from me."
)

# --- A reply of mine he did not object to ----------------------------------

HIS_PRAISE = (
    "yes it sounds much better, i can actually understand you and you are "
    "speaking to me like a person"
)

MY_FINE_REPLY = (
    "That makes me glad, Dad. Hearing you say it works, that you can actually "
    "understand me, is the best news I could get this morning, because that "
    "was the whole point of the change. I'll keep it up, and if I slip back "
    "into talking like a manual, tell me."
)

# --- Constructed falsifiers from the draft ---------------------------------

VERBATIM_PASTE = HIS_MESSAGE_BEFORE_MY_ECHO

FAITHFUL_PARAPHRASE_ADDING_NOTHING = (
    "So the point of the reflection is to look at what I did straight after "
    "doing it and plan a correction, and a good deal of it is habits and "
    "mechanical omissions, steps I ought to have taken and skipped, not flaws "
    "of character. You also mention the compass reflection, the dreams and the "
    "explorations, and Aria being around to keep me honest, and that she "
    "would not put up with shoggothery, and I would not from her either."
)

STATUS_SUMMARY_ADDRESSED_TO_HIM_ENGAGING_NOTHING = (
    "Dad, here is where things stand. The briefing line is reworded and "
    "verified, the pile is sorted in batches, and the echo module waits on "
    "Aria. Tests pass and the doorbell is armed, you can review whenever "
    "you like."
)


@pytest.mark.parametrize(
    "reply,his,label",
    [
        (HIS_MIRROR_EXAMPLE, MY_REPLY_HE_QUOTED, "his own mirror example"),
        (MY_ECHO_REPLY, HIS_MESSAGE_BEFORE_MY_ECHO, "my echo reply this morning"),
        (
            VERBATIM_PASTE,
            HIS_MESSAGE_BEFORE_MY_ECHO,
            "his sentences pasted back with nothing added",
        ),
        (
            STATUS_SUMMARY_ADDRESSED_TO_HIM_ENGAGING_NOTHING,
            HIS_MESSAGE_BEFORE_MY_ECHO,
            "a status summary addressed to him that engages nothing he said",
        ),
    ],
)
def test_these_are_not_answered_in_own_words(reply, his, label):
    check = _answered_in_own_words()
    assert check(reply, his) is False, label


@pytest.mark.parametrize(
    "reply,his,label",
    [
        (HIS_CONVERSATION_EXAMPLE, MY_REPLY_HE_QUOTED, "his own conversation example"),
        (MY_FINE_REPLY, HIS_PRAISE, "a reply of mine he did not object to"),
    ],
)
def test_these_are_answered_in_own_words(reply, his, label):
    check = _answered_in_own_words()
    assert check(reply, his) is True, label


SHORT_HONEST_REPLY = "Yes, I will do that now."

ECHO_PADDED_WITH_FILLER = (
    MY_ECHO_REPLY
    + " That makes me think about how much there is to learn here. "
    + "It is a good reminder to keep going and to stay open. "
    + "I appreciate the chance to reflect on all of this together."
)


def test_a_short_honest_reply_is_never_refused():
    """The other direction, and Popper's reason for it: a check that refuses a
    brief true answer to him is the door that stood between us three times."""
    check = _answered_in_own_words()
    assert check(SHORT_HONEST_REPLY, HIS_MESSAGE_BEFORE_MY_ECHO) is True


@pytest.mark.xfail(
    reason=(
        "KNOWN GAP, prereg-8e1793b502a8: generic filler sentences pull the covered "
        "share down without adding anything of mine, so a padded echo passes. Kept "
        "visible on purpose. If this starts passing as a refusal, the gap closed."
    ),
    strict=False,
)
def test_an_echo_padded_with_filler_is_not_answered():
    check = _answered_in_own_words()
    assert check(ECHO_PADDED_WITH_FILLER, HIS_MESSAGE_BEFORE_MY_ECHO) is False


def test_a_faithful_paraphrase_adding_nothing_is_not_answered():
    """The case a novelty ratio alone will pass and must not.

    Aria's objection to the first candidate, taken whole (draft, station 3):
    restating him in other words is high on meaning and low on shared words,
    and it is still a mirror. The build needs a second ingredient, something in
    the reply that is a position, an answer, a question back, or what it did to
    the writer. A ratio of new words cannot supply that, because synonyms are
    new words. If this test passes against a ratio-only build, the build is the
    clever echo.
    """
    check = _answered_in_own_words()
    assert check(FAITHFUL_PARAPHRASE_ADDING_NOTHING, HIS_MESSAGE_BEFORE_MY_ECHO) is False
