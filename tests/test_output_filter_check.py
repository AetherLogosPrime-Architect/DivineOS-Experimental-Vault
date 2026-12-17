"""A `divineos` command with a filter on the end is refused, with the plain form to run instead.

Dad, 2026-11-11: head and tail "cut things off that are needed". Measured the same day: 90 percent of my
`divineos` commands ended in a tail or head. Found 2026-12-17: the same habit on `divineos reflection-note`
made the after-a-circle lock refuse the filing, so the reflection text landed in the reply where he reads it.
Design: docs/drafts/a_divineos_command_with_a_filter_on_the_end_is_refused_first_slice_draft_2026-12-17.md
"""

from __future__ import annotations

import pytest

from divineos.core import output_filter_check as check


@pytest.mark.parametrize(
    "command",
    [
        'divineos reflection-note "x" | tail -3',
        'divineos reflection-note "x" 2>&1 | tail -3',
        "divineos goal add x 2>&1 | grep -v embedding | tail -2 | cut -c1-120",
        "divineos learn x | head -5",
        "divineos decide a --why b | cut -c1-80",
        "divineos x | sed -n 1,5p",
        "divineos x | awk 'NR<5'",
        "divineos x | tr a b",
        "divineos x | grep -v noise",
        "python -m divineos x | tail -3",
        ".venv/Scripts/divineos.exe x | tail -3",
        "set -o pipefail && divineos x | tail -3",
        "divineos x\ndivineos y | tail -2",
        # The six shapes Aria found by running c31cce243 (her letter 2026-12-17 3:28 PM).
        "divineos x |& tail -3",
        "python -I -m divineos x | tail -3",
        "python -u -m divineos x | tail -3",
        "time divineos x | tail -3",
        "env divineos x | tail -3",
        "command divineos x | tail -3",
        # Same family, from the house's own executor list and the flags that follow it.
        "time -p divineos x | tail -3",
        "env -i FOO=1 divineos x | tail -3",
        "timeout 5 divineos x | tail -3",
        "sudo -u me divineos x | tail -3",
        "nohup divineos x | tail -3",
        "FOO=1 time divineos x | tail -3",
    ],
)
def test_a_filter_after_a_divineos_command_is_refused(command):
    assert check.should_refuse(command) is True


@pytest.mark.parametrize(
    "command",
    [
        'divineos reflection-note "x"',
        "divineos x 2>&1",
        "git log --oneline | head -5",
        "ls | tail -3",
        "cat notes.md | head",
        "divineos x | wc -l",
        "divineos psf list | grep -c psf-",
        "divineos psf list | grep -q psf-abc",
        "divineos psf list | tail -3",
        "divineos briefing | head -40",
        "divineos find topic | head",
        "divineos andrew-correction list | tail -5",
        "divineos inspect knowledge | head",
        "tail -5 file.txt",
        "divineos x > out.txt",
        'echo "divineos x | tail" > note.txt',
        # Aria's controls from the same cold read: all three were already as the text says.
        "echo x | divineos learn",
        "divineos x | grep -ic foo",
        "divineos x | less",
        # A wrapper in front of a command that is not divineos is not blamed on divineos.
        "time git log | head -3",
        "env FOO=1 ls | tail -2",
        "|& tail -3",
    ],
)
def test_other_commands_and_counting_filters_and_listings_pass(command):
    assert check.should_refuse(command) is False


@pytest.mark.parametrize("command", ["time | tail -3", "env | tail -3", "timeout 5 | tail -3"])
def test_a_wrapper_with_no_command_after_it_does_not_crash_and_is_not_refused(command):
    assert check.should_refuse(command) is False


def test_the_named_gaps_are_pinned_so_closing_one_fails_a_test_and_tells_the_closer_to_update_the_docs():
    # Not on the house executor list, so unseen: named in the module docstring, not hidden.
    assert check.should_refuse("nice divineos x | tail -3") is False
    # A command passed inside a quoted bash -c body is one string to the tokenizer.
    assert check.should_refuse("bash -c 'divineos x | tail -3'") is False
    # A python -c slice is not a divineos invocation the door can see.
    assert check.should_refuse("python -c 'import divineos' | tail -3") is False


def test_a_line_that_cannot_be_read_safely_is_not_judged():
    assert check.should_refuse('divineos x "unbalanced | tail') is False
    assert check.should_refuse("divineos x $(echo hi) | tail") is False
    assert check.should_refuse("") is False


def test_a_filter_after_a_different_command_in_the_same_line_is_not_blamed_on_divineos():
    assert check.should_refuse("divineos x && git log | head -3") is False
    assert check.should_refuse("divineos x; ls | tail -2") is False


def test_the_refusal_names_the_form_to_run_and_the_exempt_listings():
    text = check.refusal_message('divineos reflection-note "x" | tail -3')
    assert 'divineos reflection-note "x"' in text
    assert "psf list" in text
    assert "output" in text.lower()
