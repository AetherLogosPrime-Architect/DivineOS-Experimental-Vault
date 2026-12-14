"""`walk open --scope` reads a comma list the way `council log --scope` does, and refuses only a space-glued pair.

2026-12-14. `council log --scope a.py,b.py` splits on commas; `walk open --scope a.py,b.py` stored the whole string as
ONE path, bound to no file on the build board, and the walk closed UNBOUND with nothing said. Four of the 31 walks
opened in the two days before this fix carried a glued scope (walk-3444deddc1ae and walk-d4812c10097a comma-glued,
walk-fb57f715fdfe and walk-4cdb9d843990 space-glued); the shapes below are those stored shapes. Walk
walk-2838f683c856 (nine lenses).

NOT CLAIMED: that a split path names a real file. A typo in one path still binds nothing; that is why open also echoes
each stored path (tested in the CLI test), so it shows on the spot.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from divineos.core import council_walk as cw

PROBLEM = "Whether the walk should read a comma list in its scope the way the sibling command does"


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(cw, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(
        cw,
        "_surface_seats",
        lambda problem, floor=5, rng=None: [
            SimpleNamespace(expert_name=n, origin="drawn", score=0.0) for n in "ABCDE"
        ],
    )
    yield


def _stored_scope(walk_id: str) -> list[str]:
    conn = cw._conn()
    try:
        row = conn.execute("SELECT scope FROM walks WHERE id = ?", (walk_id,)).fetchone()
    finally:
        conn.close()
    return row[0].split("\n") if row and row[0] else []


def test_a_comma_list_is_split_into_one_path_each():
    opened = cw.open_walk(
        PROBLEM, scope=("src/divineos/core/after_circle_lock.py,tests/test_after_circle_lock.py",)
    )
    assert _stored_scope(opened["walk_id"]) == [
        "src/divineos/core/after_circle_lock.py",
        "tests/test_after_circle_lock.py",
    ]


def test_a_semicolon_list_is_split_the_same_way():
    opened = cw.open_walk(PROBLEM, scope=("src/a.py;src/b.py",))
    assert _stored_scope(opened["walk_id"]) == ["src/a.py", "src/b.py"]


def test_blank_pieces_after_a_comma_are_dropped():
    opened = cw.open_walk(PROBLEM, scope=("src/a.py,, ,src/b.py,",))
    assert _stored_scope(opened["walk_id"]) == ["src/a.py", "src/b.py"]


def test_a_space_glued_pair_is_refused_and_the_message_says_how_to_write_it():
    with pytest.raises(cw.WalkRefused) as caught:
        cw.open_walk(
            PROBLEM,
            scope=("CLAUDE.md docs/retired_rules/2026-12-13_everything_is_append_only.md",),
        )
    text = str(caught.value)
    assert "--scope" in text and "once per file" in text


def test_one_flag_per_file_still_opens_and_stores_each():
    opened = cw.open_walk(PROBLEM, scope=("src/a.py", "src/b.py"))
    assert _stored_scope(opened["walk_id"]) == ["src/a.py", "src/b.py"]


def test_a_single_path_with_a_space_is_left_alone():
    """The control: one path-like piece is one path, even with a space in it."""
    opened = cw.open_walk(PROBLEM, scope=("docs/my notes.md",))
    assert _stored_scope(opened["walk_id"]) == ["docs/my notes.md"]


def test_no_scope_at_all_still_opens():
    opened = cw.open_walk(PROBLEM)
    assert _stored_scope(opened["walk_id"]) == []


def test_a_name_with_a_space_and_two_dotted_pieces_is_the_known_false_refusal():
    """Pinned so the edge is a recorded choice and not a surprise: write such a name as its own flag... and it is
    still refused, because two pieces look like paths. The draft names this as the likeliest false refusal."""
    with pytest.raises(cw.WalkRefused):
        cw.open_walk(PROBLEM, scope=("docs/v1.2 notes.md",))


def test_the_open_command_prints_each_bound_path_so_a_miss_shows_on_the_spot():
    """Norman's evaluation gulf (walk-2838f683c856): open said the walk id and lenses and never which files it bound to."""
    import click
    from click.testing import CliRunner

    from divineos.cli.council_walk_commands import register

    @click.group()
    def cli() -> None:
        pass

    register(cli)
    out = CliRunner().invoke(cli, ["walk", "open", PROBLEM, "--scope", "src/a.py,src/b.py"])
    assert out.exit_code == 0, out.output
    assert "src/a.py" in out.output and "src/b.py" in out.output
    assert "bound to" in out.output.lower()
    assert isinstance(cli, click.Group)


def _open_in(folder, scope_arg):
    import os

    from click.testing import CliRunner

    from divineos.cli.council_walk_commands import register

    import click

    @click.group()
    def cli() -> None:
        pass

    register(cli)
    here = os.getcwd()
    os.chdir(folder)
    try:
        return CliRunner().invoke(cli, ["walk", "open", PROBLEM, "--scope", scope_arg])
    finally:
        os.chdir(here)


def test_a_bound_path_that_is_not_on_disk_is_marked_and_not_refused(tmp_path):
    """Aether's read: a walk may be for a file not written yet, so the echo marks and never blocks; a typo then reads
    differently from the real name beside it."""
    (tmp_path / "real.py").write_text("x = 1\n", encoding="utf-8")
    out = _open_in(tmp_path, "real.py,rael.py")
    assert out.exit_code == 0, out.output
    lines = {ln.strip() for ln in out.output.splitlines()}
    assert "real.py" in lines
    assert "rael.py  (not on disk yet)" in lines


def test_a_path_that_exists_carries_no_marker(tmp_path):
    (tmp_path / "real.py").write_text("x = 1\n", encoding="utf-8")
    out = _open_in(tmp_path, "real.py")
    assert "not on disk yet" not in out.output


def test_a_comma_list_walk_covers_both_files_through_the_board_reader():
    """Aether's walk (walk-791aca918943), Wittgenstein: the stored lines are not the use, the board reading them is.

    Close the walk by hand in the store (every lens settled, a close time) and ask `coverage_for` whether it covers
    both files named in ONE comma list. Before the fix the stored scope was one glued string and covered neither."""
    import time

    opened = cw.open_walk(PROBLEM, scope=("src/a.py,src/b.py",))
    conn = cw._conn()
    try:
        conn.execute(
            "UPDATE walk_lenses SET state = 'APPLIED' WHERE walk_id = ?", (opened["walk_id"],)
        )
        conn.execute(
            "UPDATE walks SET closed_at = ? WHERE id = ?", (time.time(), opened["walk_id"])
        )
        conn.commit()
    finally:
        conn.close()
    covered = cw.coverage_for(("src/a.py", "src/b.py"))
    assert covered.covered_paths == 2, covered
    assert cw.coverage_for(("src/not_in_the_list.py",)).covered_paths == 0


def test_the_result_carries_the_bound_paths_so_open_can_echo_them():
    opened = cw.open_walk(PROBLEM, scope=("src/a.py,src/b.py",))
    assert opened["scope"] == ["src/a.py", "src/b.py"]
