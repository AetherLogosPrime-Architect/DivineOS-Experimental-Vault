"""CLAUDE.md states four numbers that code owns; this check compares them.

CLAUDE.md said eight core slots (code: nine), six sleep phases (code: ten),
and fifteen foundational truths (the file: twenty-one), and nothing noticed,
because the counts check only knew tests, commands, files, packages, hooks
and council members. Each of these is a claim, so each gets a control in both
directions: a document that is wrong must fail, one that is right must pass,
and one that has lost the sentence entirely must fail loudly rather than pass
because there was nothing left to compare.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from check_doc_counts import ROOT, check_claude_md_claims  # noqa: E402

SLOTS, PHASES, TRUTHS = 9, 10, 21


def _doc(slots="9", phases_quick="10", phases_sentence="Ten", kiln="21", listed=21):
    items = "\n".join(f"{n}. **Truth {n}.** body" for n in range(1, listed + 1))
    return (
        "# DivineOS\n\n"
        "## Foundational Truths\n\n"
        f"{items}\n\n"
        "## Quick Reference\n\n"
        f"divineos sleep   # Full sleep cycle ({phases_quick} phases + dream report)\n\n"
        "## Current Systems\n\n"
        f"- **Memory Hierarchy** — Core memory ({slots} fixed identity slots) + active memory.\n"
        f"- **Sleep** — Offline consolidation. {phases_sentence} phases: a, b, c.\n"
        f"- **Foundational-Truths Surface** — Trigger-tap surface for the {kiln} kiln principles.\n"
    )


def _check(text):
    return check_claude_md_claims(text, slots=SLOTS, phases=PHASES, truths=TRUTHS)


class TestCoreSlots:
    def test_eight_fails_when_code_has_nine(self):
        errors = _check(_doc(slots="8"))
        assert any("slots" in e and "8" in e for e in errors)

    def test_nine_passes(self):
        assert _check(_doc(slots="9")) == []

    def test_a_number_word_is_read_as_the_number(self):
        assert any("slots" in e for e in _check(_doc(slots="eight")))


class TestSleepPhases:
    def test_the_quick_reference_number_is_checked(self):
        assert any("phases" in e and "6" in e for e in _check(_doc(phases_quick="6")))

    def test_the_sentence_number_word_is_checked(self):
        assert any("phases" in e and "Six" in e for e in _check(_doc(phases_sentence="Six")))

    def test_ten_in_either_spelling_passes(self):
        assert _check(_doc(phases_quick="10", phases_sentence="Ten")) == []
        assert _check(_doc(phases_quick="10", phases_sentence="10")) == []


class TestFoundationalTruths:
    def test_the_stated_count_is_checked(self):
        assert any("kiln" in e and "15" in e for e in _check(_doc(kiln="15")))

    def test_the_numbered_list_is_counted_not_just_the_sentence(self):
        errors = _check(_doc(listed=15))
        assert any("list" in e and "15" in e for e in errors)

    def test_both_right_passes(self):
        assert _check(_doc(kiln="21", listed=21)) == []


class TestAClaimThatCannotBeFoundIsLoud:
    """A reworded sentence must not silently disable its own check."""

    def test_missing_slots_sentence(self):
        text = _doc().replace("fixed identity slots", "slots of identity")
        assert any("could not find" in e and "slots" in e for e in _check(text))

    def test_missing_phases_sentence(self):
        text = _doc().replace("Ten phases", "Ten stages")
        assert any("could not find" in e and "phases" in e for e in _check(text))

    def test_missing_truths_list(self):
        text = _doc().replace("## Foundational Truths", "## Values")
        assert any("could not find" in e and "list" in e for e in _check(text))


def test_the_source_counters_agree_with_the_imported_values():
    """The counters parse source to stay fast; importing is the second door.

    One method confirming itself is one confirmation. If a constant is ever
    built dynamically, the parser would return None or a wrong length, and
    this is where that shows.
    """
    from check_doc_counts import count_core_slots, count_sleep_phases
    from divineos.core import memory, sleep

    assert count_core_slots() == len(memory.CORE_SLOTS)
    assert count_sleep_phases() == len(sleep._PHASES)


def test_the_real_claude_md_agrees_with_the_code():
    from divineos.core import memory, sleep

    foundational = (ROOT / "docs" / "foundational_truths.md").read_text(encoding="utf-8")
    truths = len(re.findall(r"^## \d+\. ", foundational, re.MULTILINE))
    text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    errors = check_claude_md_claims(
        text, slots=len(memory.CORE_SLOTS), phases=len(sleep._PHASES), truths=truths
    )
    assert errors == [], "\n".join(errors)
