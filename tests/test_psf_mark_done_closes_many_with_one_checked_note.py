"""`divineos psf mark-done` takes more than one id, and the evidence is checked once for the whole call.

Why: the shelf of repair orders filed from reflections is thousands of rows long, many of which restate one gap in
different words. Closing a group of them one command at a time is thousands of runs, and the only way round that was a
script that calls the closer directly, which goes around the evidence check. So the command itself closes several, with
the SAME check: the note must name a real commit or an existing file, or nothing is closed.

Dad, 2026-12-17: "lets clear out the stumbles and remove the ones you have already fixed". His standing rule of
2026-09-09 stays: no bulk fixes, piece by piece, each row read before it moves; the command decides nothing, the one
who lists the ids has read each row. Nothing is deleted: a closed row moves to the archive with the note.
"""

from __future__ import annotations

import click
from click.testing import CliRunner

from divineos.cli import psf_commands
from divineos.core.structural_fix_tracker import list_pending, record_pending_fix


def _cli() -> click.Group:
    group = click.Group()
    psf_commands.register(group)
    return group


def _three_rows() -> list[str]:
    return [
        record_pending_fix(f"the door should do thing number {n}", source_kind="reflection")
        for n in (1, 2, 3)
    ]


def test_several_ids_close_together_on_one_note_that_names_a_real_file(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "the_fix.py").write_text("x = 1\n", encoding="utf-8")
    ids = _three_rows()
    result = CliRunner().invoke(
        _cli(), ["psf", "mark-done", *ids, "--note", "closed by the_fix.py"]
    )
    assert result.exit_code == 0, result.output
    assert list_pending() == []
    assert all(i in result.output for i in ids)


def test_each_closed_row_is_shown_with_the_first_words_of_its_text(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "the_fix.py").write_text("x = 1\n", encoding="utf-8")
    ids = _three_rows()
    result = CliRunner().invoke(
        _cli(), ["psf", "mark-done", *ids, "--note", "closed by the_fix.py"]
    )
    assert "the door should do thing number 2" in result.output


def test_a_note_that_names_nothing_real_closes_none_of_them(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    ids = _three_rows()
    result = CliRunner().invoke(
        _cli(), ["psf", "mark-done", *ids, "--note", "handled it, trust me"]
    )
    assert result.exit_code == 1
    assert len(list_pending()) == 3


def test_an_unknown_id_is_named_and_the_known_ones_still_close(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "the_fix.py").write_text("x = 1\n", encoding="utf-8")
    ids = _three_rows()
    result = CliRunner().invoke(
        _cli(),
        ["psf", "mark-done", ids[0], "psf-notarealid", ids[1], "--note", "closed by the_fix.py"],
    )
    assert result.exit_code == 1, "an unknown id must not pass as a clean close"
    assert "psf-notarealid" in result.output
    assert [e["id"] for e in list_pending()] == [ids[2]]


def test_one_id_still_works_as_it_did(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_HOME", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    (tmp_path / "the_fix.py").write_text("x = 1\n", encoding="utf-8")
    ids = _three_rows()
    result = CliRunner().invoke(
        _cli(), ["psf", "mark-done", ids[0], "--note", "closed by the_fix.py"]
    )
    assert result.exit_code == 0, result.output
    assert [e["id"] for e in list_pending()] == ids[1:]
