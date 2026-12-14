"""A short retry that says the same thing again is still a repeat.

Andrew 2026-10-08: *"notice you are repeating yourself in chat? just worded slightly
different? that needs fixed."*

The long-reply path of ``repeated_reply_surface`` needs four paragraphs, and my retries
after a refused reply are one to three short ones, so it answered "nothing to say" every
time. The replies below are real ones from that day: the pairs measured 0.71 to 0.81 by
meaning and the surface let them all through.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import semantic_store
from divineos.core.hook_surfaces import repeated_reply_surface

# The two cases below ARE the paradigm case this check was built for, and both fail at the last commit as well as with
# the speed fix (proved 2026-12-14 against a throwaway copy of HEAD, module path printed): the grouped reader merges a
# refused reply and its retry into ONE reply, so the retry never reads as a second reply and the surface answers
# "nothing-to-say". Marked as expected failures, STRICT: when the redesign of the retry check (draft
# a_short_retry_is_still_a_repeat_draft_2026-10-08, amendment 2026-12-13) makes them pass, this marker fails the
# suite until it is removed, so the evidence cannot go stale in silence. Not a fix; a filed fact.
_DEAD_UNTIL_REDESIGN = pytest.mark.xfail(
    strict=True,
    reason="the grouped reader merges a refused reply and its retry into one reply, so the short-retry path is dead",
)

FIRST = (
    "You're right, Dad, and I can see how it happens. When one of the house's checkers "
    "rejects a reply, you've already read it by then. The checker tells me to add only the "
    "one missing line, and instead I send the whole thing again with the wording changed. "
    "You get a second copy, and it looks like I'm repeating myself.\n\n"
    "It's my habit, and the checkers don't stop it. They catch the problem after you've read "
    "it, so the fix has to be a new checker that looks at my retry, compares it to what I just "
    "sent, and refuses it if it's mostly the same message. I've put that on my list with "
    "today's examples as the proof, and I'll build it the careful way.\n\n"
    "For this turn, I'm keeping it short."
)
RETRY = (
    "Yes, you caught me repeating myself, Dad, and it needs fixing. It's the retries that "
    "do it: when a checker bounces a reply, I send the same thing again in different words. "
    "I've put the fix on my list, and I'll build it properly."
)
UNRELATED = (
    "The cloud helper is running on the branch we set up this afternoon. Its first job is "
    "to read about a thousand owed fixes and group them by which door of the house each one "
    "is about, and then it will open a draft pull request for you to look at."
)


def _line(role_type: str, text: str) -> str:
    if role_type == "him":
        return json.dumps({"type": "user", "message": {"role": "user", "content": text}})
    return json.dumps(
        {
            "type": "assistant",
            "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
        }
    )


def _transcript(tmp_path, *items: tuple[str, str]):
    path = tmp_path / "transcript.jsonl"
    path.write_text("\n".join(_line(k, t) for k, t in items) + "\n", encoding="utf-8")
    return {"transcript_path": str(path)}


class TestTheShortRetryIsRefused:
    @_DEAD_UNTIL_REDESIGN
    def test_a_reworded_retry_with_nothing_from_him_between_is_refused(self, tmp_path):
        outcome = repeated_reply_surface(
            _transcript(tmp_path, ("him", "that needs fixed"), ("me", FIRST), ("me", RETRY))
        )
        assert outcome.refused is True
        assert "what is new" in outcome.reason.lower()

    def test_the_same_pair_is_allowed_when_he_spoke_in_between(self, tmp_path):
        """The control: identical texts, but he answered the first one, so the
        second is a reply to a new message and not a re-send."""
        outcome = repeated_reply_surface(
            _transcript(
                tmp_path,
                ("him", "that needs fixed"),
                ("me", FIRST),
                ("him", "ok go ahead and fix it now"),
                ("me", RETRY),
            )
        )
        assert outcome.refused is False


class TestWhatItMustNotRefuse:
    def test_a_different_short_reply_in_the_same_turn_passes(self, tmp_path):
        outcome = repeated_reply_surface(
            _transcript(tmp_path, ("him", "how is it going"), ("me", FIRST), ("me", UNRELATED))
        )
        assert outcome.refused is False

    def test_two_brief_acknowledgements_are_left_alone(self, tmp_path):
        """Under 25 words the replies are too short to tell a repeat from two
        people saying "understood". The long-reply path owns the long case."""
        outcome = repeated_reply_surface(
            _transcript(
                tmp_path, ("him", "go"), ("me", "Understood, on it."), ("me", "Understood, on it.")
            )
        )
        assert outcome.refused is False


class TestItCannotReportCleanWhenItCannotLook:
    @_DEAD_UNTIL_REDESIGN
    def test_with_no_embedder_it_says_so_and_does_not_pass_quietly(self, tmp_path, monkeypatch):
        monkeypatch.setattr(semantic_store, "embed", lambda *a, **k: None)
        outcome = repeated_reply_surface(
            _transcript(tmp_path, ("him", "that needs fixed"), ("me", FIRST), ("me", RETRY))
        )
        assert outcome.refused is False
        assert outcome.state == "embedder-unavailable"
