"""A plain yes that puts an INTEGRATED row on the held shelf says the integrated count moved (879, item A).

Held rows are outside the rate, so a row that was INTEGRATED and is now held lowers the integrated count.
The typed `confirm-hold` says so; the plain-yes `confirm-hold-plain` (the one used in ordinary chat since
2026-11-24) said only "It was INTEGRATED before." Same effect on the rate, spoken by one door and not the other.
The sentence now lives once, in a helper both commands call. Every test carries a control: an OPEN row never
gets the line, because for an OPEN row it would be false. Aether's cold read held 879 on this.
"""

from __future__ import annotations

import inspect
import itertools
import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from divineos.cli import andrew_correction_commands as commands
from divineos.cli import cli
from divineos.core import andrew_correction_tracker as act

WHY = "his words from the hard months were pain, not a task with a fix"
MEANING = "he answered my question about putting these rows on the shelf with a yes"
THE_SENTENCE = "leaves the integrated count: held rows are outside the rate."

_made = itertools.count(1)


@pytest.fixture(autouse=True)
def _isolate_home(monkeypatch, tmp_path):
    monkeypatch.setattr(act, "divineos_home", lambda: tmp_path)
    yield


def _row(status: str) -> int:
    """A row of his in the given status, proposed for the shelf and waiting on his yes."""
    row = act.file_correction(f"a row of his words, number {next(_made)}, that I think is grief")
    conn = act._conn()
    try:
        conn.execute("UPDATE andrew_corrections SET status = ? WHERE id = ?", (status, row))
        conn.commit()
    finally:
        conn.close()
    assert act.propose_hold(row, WHY)
    return row


def _transcript(tmp_path: Path, asking: str, reply: str) -> str:
    records = [
        {"type": "assistant", "message": {"content": [{"type": "text", "text": asking}]}},
        {"type": "user", "message": {"role": "user", "content": reply}},
    ]
    path = tmp_path / "session.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return str(path)


def _plain_yes(tmp_path, *rows: int):
    named = ", ".join(f"#{r}" for r in rows)
    path = _transcript(
        tmp_path, f"I would like to put {named} on the held shelf. Is that right?", "yes please"
    )
    return CliRunner().invoke(
        cli,
        [
            "andrew-correction",
            "confirm-hold-plain",
            *[str(r) for r in rows],
            "--his-words",
            "yes please",
            "--meaning",
            MEANING,
            "--transcript",
            path,
        ],
    )


def test_a_plain_yes_on_an_integrated_row_says_it_leaves_the_integrated_count(tmp_path):
    row = _row("INTEGRATED")
    result = _plain_yes(tmp_path, row)
    assert result.exit_code == 0, result.output
    assert THE_SENTENCE in result.output
    assert f"#{row}" in result.output


def test_control_a_plain_yes_on_an_open_row_never_says_the_count_moved(tmp_path):
    result = _plain_yes(tmp_path, _row("OPEN"))
    assert result.exit_code == 0, result.output
    assert "held shelf" in result.output, "control: the confirmation itself still prints"
    assert "integrated count" not in result.output


def test_a_misfiled_row_never_says_the_count_moved(tmp_path):
    result = _plain_yes(tmp_path, _row("MISFILED"))
    assert result.exit_code == 0, result.output
    assert "integrated count" not in result.output


def test_mixed_rows_say_it_only_for_the_integrated_one(tmp_path):
    integrated, still_open = _row("INTEGRATED"), _row("OPEN")
    result = _plain_yes(tmp_path, integrated, still_open)
    assert result.exit_code == 0, result.output
    assert result.output.count("integrated count") == 1
    line = next(ln for ln in result.output.splitlines() if "integrated count" in ln)
    assert f"#{still_open}" not in line


def test_the_sentence_is_true_the_integrated_count_really_falls_by_one(tmp_path):
    # Popper's severe test: the note claims the count moved, so read the count itself through the real command.
    row = _row("INTEGRATED")
    before = act.integration_rate()
    result = _plain_yes(tmp_path, row)
    after = act.integration_rate()
    assert result.exit_code == 0, result.output
    assert after["integrated"] == before["integrated"] - 1
    assert after["held"] == before["held"] + 1


def test_control_the_count_of_an_open_row_does_not_touch_the_integrated_figure(tmp_path):
    row = _row("OPEN")
    before = act.integration_rate()
    _plain_yes(tmp_path, row)
    after = act.integration_rate()
    assert after["integrated"] == before["integrated"]
    assert after["held"] == before["held"] + 1


def test_the_note_is_a_quiet_aside_not_an_alarm(tmp_path):
    # Tannen: the frame is a fact about the rate. The typed command prints it in bright_black on its own line.
    result = _plain_yes(tmp_path, _row("INTEGRATED"))
    lines = result.output.splitlines()
    note_at = next(i for i, ln in enumerate(lines) if "integrated count" in ln)
    assert "held shelf" in lines[note_at - 1], "the confirmation comes first, the aside under it"
    assert lines[note_at].startswith("    "), (
        "indented under the confirmation, like the typed command"
    )


def test_a_refused_confirmation_says_nothing_about_the_count(tmp_path):
    row = _row("INTEGRATED")
    path = _transcript(tmp_path, "How did the night go?", "yes")
    result = CliRunner().invoke(
        cli,
        [
            "andrew-correction",
            "confirm-hold-plain",
            str(row),
            "--his-words",
            "yes",
            "--meaning",
            MEANING,
            "--transcript",
            path,
        ],
    )
    assert result.exit_code == 1
    assert "integrated count" not in result.output


BACK_SENTENCE = "is back in the integrated count: it counts in the rate again."


def _unhold(row: int):
    return CliRunner().invoke(cli, ["andrew-correction", "unhold", str(row)])


def _status_of(row: int) -> str:
    conn = act._conn()
    try:
        return conn.execute(
            "SELECT status FROM andrew_corrections WHERE id = ?", (row,)
        ).fetchone()[0]
    finally:
        conn.close()


def _listed_integrated() -> int:
    """The Integrated figure as the list command prints it: a second door to the same number."""
    out = CliRunner().invoke(cli, ["andrew-correction", "list"]).output
    return int(out.split("Integrated:")[1].split()[0])


def test_unhold_of_an_integrated_row_says_it_is_back_in_the_count_and_the_count_agrees(tmp_path):
    row = _row("INTEGRATED")
    assert _plain_yes(tmp_path, row).exit_code == 0
    before, listed_before = act.integration_rate(), _listed_integrated()
    result = _unhold(row)
    after, listed_after = act.integration_rate(), _listed_integrated()
    assert result.exit_code == 0, result.output
    assert BACK_SENTENCE in result.output
    assert _status_of(row) == "INTEGRATED", "the row must come back as it was, not as OPEN"
    assert after["integrated"] == before["integrated"] + 1 and after["held"] == before["held"] - 1
    assert listed_after == listed_before + 1, "a second door to the same number agrees"


def test_control_unhold_of_a_row_held_from_open_never_says_the_count_moved(tmp_path):
    row = _row("OPEN")
    assert _plain_yes(tmp_path, row).exit_code == 0
    before = act.integration_rate()
    result = _unhold(row)
    assert result.exit_code == 0, result.output
    assert "off the shelf" in result.output, "control: the unhold itself still prints"
    assert "integrated count" not in result.output
    assert act.integration_rate()["integrated"] == before["integrated"]


def test_withdrawing_a_proposal_for_an_integrated_row_says_nothing_about_the_count():
    row = _row("INTEGRATED")  # proposed, never held: nothing moved in the count
    before = act.integration_rate()
    result = _unhold(row)
    assert result.exit_code == 0, result.output
    assert "integrated count" not in result.output
    assert act.integration_rate()["integrated"] == before["integrated"]


def test_a_refused_unhold_says_nothing_about_the_count():
    row = act.file_correction("a row of his words that was never proposed and never held")
    result = _unhold(row)
    assert result.exit_code == 1
    assert "integrated count" not in result.output


def test_a_legacy_held_row_with_no_stored_prior_status_comes_back_open_and_says_nothing():
    row = _row("OPEN")
    conn = act._conn()
    try:
        conn.execute(
            "UPDATE andrew_corrections SET status = 'HELD', status_before_hold = NULL WHERE id = ?",
            (row,),
        )
        conn.commit()
    finally:
        conn.close()
    result = _unhold(row)
    assert result.exit_code == 0, result.output
    assert _status_of(row) == "OPEN"
    assert "integrated count" not in result.output


@pytest.mark.parametrize("was", [None, "", "OPEN", "MISFILED", "DEFERRED", "HELD"])
def test_the_back_direction_is_empty_for_anything_that_was_not_integrated(was):
    assert commands.integrated_count_note(was, back=True) == ""


def test_the_two_directions_are_two_sentences_of_one_helper():
    leaving = commands.integrated_count_note("INTEGRATED")
    back = commands.integrated_count_note("INTEGRATED", back=True)
    assert leaving != back and "leaves" in leaving and BACK_SENTENCE in back
    assert "rises" not in back and "falls" not in back, (
        "the rate can move either way; say only that it counts"
    )


@pytest.mark.parametrize("was", [None, "", "OPEN", "MISFILED", "DEFERRED", "HELD"])
def test_the_helper_is_empty_for_anything_that_was_not_integrated(was):
    assert commands.integrated_count_note(was) == ""


def test_the_helper_carries_the_typed_commands_existing_words_exactly():
    note = commands.integrated_count_note("INTEGRATED")
    assert "It was INTEGRATED, so it " + THE_SENTENCE == note.strip()


def test_the_sentence_lives_once_and_both_commands_call_the_helper():
    source = inspect.getsource(commands)
    assert source.count(THE_SENTENCE) == 1, "a pasted copy is how two doors drift apart"
    assert source.count("integrated_count_note(") >= 3, (
        "the definition and one call in each command"
    )
