"""The Change Map scan: by words, by number, honest about its age and about missing data.

Dad, 2026-11-01: he says "do we have X", the map is scanned, the answer is a PR number he can type into the map.
Controls: a topic with no match says so; a missing file is a loud error, not an empty answer; a title hit outranks a
body hit; a number not in the map says it may be newer.
"""

import json

import pytest
from click.testing import CliRunner

from divineos.core import change_map_find

MAP = {
    "as_of": "October 31, 2026",
    "prs": [
        {
            "n": 512,
            "t": "The clock is on every prompt",
            "s": "MERGED",
            "is": "Date and time on each message",
            "did": "Puts the real clock where I read it.",
        },
        {
            "n": 300,
            "t": "Council walk pins stand as tests",
            "s": "MERGED",
            "is": "Pins",
            "did": "A clock-based check was replaced; walk pins now run as tests.",
        },
        {
            "n": 41,
            "t": "Exploration recall",
            "s": "MERGED",
            "is": "Recall of exploration entries",
            "did": "Brings back earlier exploration entries.",
        },
    ],
}


@pytest.fixture()
def saved(tmp_path, monkeypatch):
    path = tmp_path / "change_map.json"
    path.write_text(json.dumps(MAP), encoding="utf-8")
    monkeypatch.setenv("DIVINEOS_CHANGE_MAP", str(path))
    return path


def test_a_topic_finds_the_change_that_names_it(saved):
    hits, as_of = change_map_find.find("do we already have a clock on the prompt")
    assert hits[0][1]["n"] == 512
    assert as_of == "October 31, 2026"


def test_a_title_hit_outranks_a_body_hit(saved):
    hits, _ = change_map_find.find("clock")
    assert [h[1]["n"] for h in hits] == [512, 300]


def test_the_matched_words_are_shown_so_a_wrong_match_is_visible(saved):
    hits, _ = change_map_find.find("exploration recall")
    assert hits[0][2] == ["exploration", "recall"]


def test_no_match_returns_no_hits(saved):
    hits, _ = change_map_find.find("interactive website for visitors")
    assert hits == []


def test_show_by_number(saved):
    pr, _ = change_map_find.show(512)
    assert pr["t"].startswith("The clock")
    missing, _ = change_map_find.show(9999)
    assert missing is None


def test_a_missing_map_is_a_loud_error_not_an_empty_answer(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CHANGE_MAP", str(tmp_path / "nope.json"))
    with pytest.raises(FileNotFoundError):
        change_map_find.find("clock")


def test_the_command_prints_the_number_the_age_and_the_matched_words(saved):
    from divineos.cli import cli

    result = CliRunner().invoke(cli, ["change-map", "find", "clock", "prompt"])
    assert result.exit_code == 0, result.output
    assert "#512" in result.output and "map taken October 31, 2026" in result.output
    assert "matched:" in result.output


def test_a_single_word_match_in_a_description_is_called_weak(saved):
    from divineos.cli import cli

    result = CliRunner().invoke(cli, ["change-map", "find", "walk", "pins"])
    assert result.exit_code == 0, result.output
    strong = CliRunner().invoke(cli, ["change-map", "find", "council", "walk", "pins"])
    assert "only weak matches" not in strong.output
    weak = CliRunner().invoke(cli, ["change-map", "find", "replaced"])
    assert "only weak matches" in weak.output


def test_the_command_says_when_a_number_is_not_in_the_map(saved):
    from divineos.cli import cli

    result = CliRunner().invoke(cli, ["change-map", "show", "9999"])
    assert "may be newer than the map" in result.output
