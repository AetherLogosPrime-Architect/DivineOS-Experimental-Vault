"""Stumbles that differ by one word are one kind (Aether, 2026-11-15; walk-75817490bab0).

The reflection hold asks for one ending per distinct stumble kind. A council lens refusal carries the lens name in
its error text ("Error: Einstein had not been delivered to you in this walk..."), so eighteen lens names were
eighteen kinds and the hold listed about thirty lines on five posts in a row. Two stumbles whose error text is the
same except for one word (at least four words, the same number of them) are one kind: their counts add, the varying
word shows as *, and one note naming the kind with one ending takes them all up.

Draft: docs/drafts/stumbles_that_differ_by_one_word_are_one_kind_draft_2026-11-15.md
"""

from __future__ import annotations

import pytest

from divineos.core import reflection_room as rr

LENSES = (
    "Einstein",
    "Minsky",
    "Feynman",
    "Wittgenstein",
    "Dijkstra",
    "Schneier",
    "Penrose",
    "Taleb",
)


def _lens_error(name: str) -> str:
    return f"Error: {name} had not been delivered to you in this walk. It is delivered now, below, and recorded."


def _records(errors: list[str]) -> list[dict]:
    """His message, then one tool call and an erroring result for each error text, then a reply."""
    recs: list[dict] = [
        {"type": "user", "message": {"role": "user", "content": "go on with the walk"}}
    ]
    for i, text in enumerate(errors):
        recs.append(
            {
                "type": "assistant",
                "message": {"content": [{"type": "tool_use", "id": f"t{i}", "name": "Bash"}]},
            }
        )
        recs.append(
            {
                "type": "user",
                "message": {
                    "role": "user",
                    "content": [
                        {
                            "type": "tool_result",
                            "tool_use_id": f"t{i}",
                            "is_error": True,
                            "content": text,
                        }
                    ],
                },
            }
        )
    recs.append({"type": "assistant", "message": {"content": [{"type": "text", "text": "Done."}]}})
    return recs


def test_eight_lens_refusals_are_one_kind_with_a_count_of_eight():
    worked, stumbles, _ = rr.this_turn(_records([_lens_error(n) for n in LENSES]))
    assert worked is True
    assert len(stumbles) == 1, [s.key for s in stumbles]
    assert stumbles[0].count == 8
    assert "*" in stumbles[0].key  # the varying word is shown as a slot, not as one lens's name


def test_the_merged_kind_has_a_token_a_note_can_name():
    _, stumbles, _ = rr.this_turn(_records([_lens_error(n) for n in LENSES]))
    assert stumbles[0].token == "delivered"


def test_one_note_naming_the_kind_with_one_ending_takes_all_eight_up():
    _, stumbles, _ = rr.this_turn(_records([_lens_error(n) for n in LENSES]))
    reply = "work\n\n## REFLECTION\n[delivered] each lens hands itself over on a first apply; owed: a read-only deliver command."
    assert rr.taken_up(reply, stumbles) is True


def test_a_note_that_does_not_name_the_kind_still_leaves_it_open():
    _, stumbles, _ = rr.this_turn(_records([_lens_error(n) for n in LENSES]))
    reply = "work\n\n## REFLECTION\n[other] something unrelated; owed: nothing."
    assert rr.taken_up(reply, stumbles) is False


def test_the_total_count_is_kept_when_kinds_are_merged():
    a = rr.Stumble("Error: Einstein had not been delivered to you in this walk.", 2, "e")
    b = rr.Stumble("Error: Minsky had not been delivered to you in this walk.", 3, "m")
    merged = rr.group_one_word_variants([a, b])
    assert len(merged) == 1 and merged[0].count == 5
    assert merged[0].example == "e"  # the first example is kept


def test_two_errors_that_differ_in_two_words_stay_two():
    a = rr.Stumble("Error: the file report was not found in the folder", 1, "")
    b = rr.Stumble("Error: the folder report was missing in the folder", 1, "")
    assert len(rr.group_one_word_variants([a, b])) == 2


def test_keys_with_a_different_number_of_words_never_merge():
    a = rr.Stumble("Error: Einstein had not been delivered to you", 1, "")
    b = rr.Stumble("Error: Minsky had not been delivered to you today", 1, "")
    assert len(rr.group_one_word_variants([a, b])) == 2


@pytest.mark.parametrize("short", ["Exit code #", "bad thing now", "x y z"])
def test_short_keys_under_four_words_are_never_merged(short):
    a = rr.Stumble(short, 1, "")
    b = rr.Stumble(short.replace(short.split()[0], "other", 1), 1, "")
    assert len(rr.group_one_word_variants([a, b])) == 2


def test_structured_names_are_left_alone_even_if_they_differ_by_one_word():
    # their variation IS the identity (which door refused, which exception crashed), never a slot
    keys = [
        "refused by unread_letter",
        "refused by heredoc_escape",
        "crashed: IndexError",
        "crashed: KeyError",
        "held at Stop: YOU SAID alpha beta gamma AND STOPPED",
        "held at Stop: YOU SAID delta beta gamma AND STOPPED",
    ]
    stumbles = [rr.Stumble(k, 1, "") for k in keys]
    assert [s.key for s in rr.group_one_word_variants(stumbles)] == keys


def test_empty_and_single_lists_come_back_unchanged():
    assert rr.group_one_word_variants([]) == []
    one = [rr.Stumble("Error: Einstein had not been delivered to you", 1, "x")]
    assert rr.group_one_word_variants(one) == one


def test_a_truncated_last_word_does_not_stop_two_kinds_from_merging():
    """The key is cut at 80 characters, so a longer lens name cuts the last word earlier. The cut word is not
    compared when a key is at the cut, otherwise the longest names would never merge with the shortest."""
    short = _lens_error("Taleb")
    long = _lens_error("Wittgenstein")
    keys = [rr._key(short), rr._key(long)]
    assert all(len(k) >= 78 for k in keys)
    merged = rr.group_one_word_variants([rr.Stumble(k, 1, "") for k in keys])
    assert len(merged) == 1 and merged[0].count == 2
