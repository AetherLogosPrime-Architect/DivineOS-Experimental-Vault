"""Tests for say_numbers.py. Run: <venv python> -m pytest -q aletheia_seat/tools/test_say_numbers.py
Each test names the real mistake it pins."""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import say_numbers as nb  # noqa: E402


def test_two_values_are_never_called_typical():
    # 2026-12-21: 'the watcher looks every 4 to 5 seconds' from the two newest reports; the whole record's median was 1.14
    text = nb.describe([4.2, 4.9], "s")
    assert "n=2" in text and "too few" in text and "median" not in text


def test_enough_values_give_a_median_and_always_carry_their_count_and_spread():
    vals = [1.1, 0.9, 1.4, 1.2, 1.0, 0.58, 9.94, 1.3, 1.15, 1.05, 1.2]
    text = nb.describe(vals, "s")
    assert text.startswith("median 1.15 s") and "n=11" in text and "max 9.94 s" in text and "min 0.58 s" in text


def test_the_median_is_not_dragged_by_one_large_outlier_but_the_mean_shows_it():
    vals = [1.0] * 10 + [100.0]
    text = nb.describe(vals)
    assert text.startswith("median 1") and "mean 10" in text and "max 100" in text


def test_the_threshold_is_exact():
    assert "too few" in nb.describe([1.0] * 9)
    assert "median" in nb.describe([1.0] * 10)
    assert "median" in nb.describe([1.0] * 3, min_n=3)


def test_no_values_say_so():
    assert "no values" in nb.describe([])


def test_a_count_is_always_said_with_its_whole():
    assert nb.rate(28, 30) == "28 of 30 (93%)"
    assert nb.rate(0, 12) == "0 of 12 (0%)"
    assert "no whole" in nb.rate(3, 0)
    with pytest.raises(ValueError):
        nb.rate(31, 30)
    with pytest.raises(ValueError):
        nb.rate(-1, 30)


def test_the_command_line_reads_numbers_and_refuses_words(capsys):
    assert nb.main(["1", "2", "3"]) == 0
    assert "n=3" in capsys.readouterr().out
    assert nb.main(["1", "two"]) == 2
