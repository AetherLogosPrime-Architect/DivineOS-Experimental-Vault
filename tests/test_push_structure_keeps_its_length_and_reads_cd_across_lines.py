"""Two obligations the newline change takes on (walk-a4fa4e66064d, Dijkstra and Lovelace).

1. The structure text keeps the command's LENGTH, one character for one character, because
   push_cwd slices the original command by offsets read from it. Blanking a heredoc body and
   turning a newline into a separator must not add or remove a character.
2. Now that a newline separates commands, a `cd` on an earlier line reaches a push on a later
   line, so push_cwd names that folder. The literal single-line form is the control.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from divineos.core.push_detection import _structure, is_git_push_command, push_cwd


@pytest.mark.parametrize(
    "command",
    [
        "git push origin main",
        "echo a\ngit push origin main",
        "echo a\r\ngit push origin main",
        "cat <<'EOF'\ngit push origin main\nEOF\ngit push -u origin x",
        "cat <<EOF\nbody\nEOF\ngit push origin main",
        "cat <<EOF\ngit push origin main\n",
        'echo "line one\ngit push origin main"\ngit push origin main',
        "echo a \\\ngit push origin main",
        "",
    ],
)
def test_the_structure_text_has_the_length_of_the_command(command: str) -> None:
    assert len(_structure(command)) == len(command)


def test_a_lookalike_opener_does_not_hide_a_real_push() -> None:
    """Aria, 2026-12-05, found by running them: a `<<WORD` that is not a heredoc (a comment, or
    an arithmetic shift) must not blank a real push as if it were a body. Controls first."""
    assert is_git_push_command("echo a\ngit push origin main") is True  # control alive
    assert is_git_push_command("cat <<EOF\ngit push origin main\nEOF") is False  # real body is data
    assert is_git_push_command("echo hi # see <<EOF\ngit push origin main\nEOF") is True
    assert is_git_push_command("n=$((1<<n))\ngit push origin main\nn") is True
    assert is_git_push_command("(( x = 1<<n ))\ngit push origin main\nn") is True


def test_an_unquoted_heredoc_runs_a_substitution_so_a_push_inside_it_is_seen() -> None:
    """Aria, 2026-12-05: an unquoted heredoc expands $( ) and backticks, so a push there RUNS.
    The line between data and runs is a quoted versus an unquoted delimiter. Controls first."""
    assert is_git_push_command("cat <<'EOF'\n$(git push origin main)\nEOF") is False  # quoted: data
    assert is_git_push_command("cat <<EOF\ngit push origin main\nEOF") is False  # plain text only
    assert is_git_push_command("cat <<EOF\n$(echo hi)\ngit push origin main\nEOF") is False
    assert is_git_push_command("cat <<EOF\n$(git push origin main)\nEOF") is True
    assert is_git_push_command("cat <<EOF\n`git push origin main`\nEOF") is True
    assert is_git_push_command("cat <<EOF\nfirst\nx $(cd a && git push origin main) y\nEOF") is True
    assert is_git_push_command("echo `git push origin main`") is True  # a bare substitution too


def test_a_real_heredoc_after_a_lookalike_still_blanks_its_body() -> None:
    command = "echo hi # see <<EOF\ncat <<EOF\ngit push origin main\nEOF"
    assert is_git_push_command(command) is False
    assert is_git_push_command("n=$((1<<2))\ncat <<EOF\ngit push origin main\nEOF") is False


@pytest.fixture()
def tree(tmp_path: Path) -> str:
    folder = tmp_path / "work tree"
    folder.mkdir()
    subprocess.run(["git", "init", "-q", str(folder)], check=True, timeout=60)
    return folder.as_posix()


def test_a_cd_on_an_earlier_line_names_the_tree_of_a_push_on_a_later_one(tree: str) -> None:
    assert push_cwd(f'cd "{tree}" && git push origin x', windows=False) == tree  # control alive
    assert push_cwd(f'cd "{tree}"\ngit push origin x', windows=False) == tree


def test_a_cd_inside_a_heredoc_body_is_data_not_a_folder(tree: str) -> None:
    command = f"cat <<'EOF'\ncd \"{tree}\"\nEOF\ngit push origin x"
    assert push_cwd(command, windows=False) is None
