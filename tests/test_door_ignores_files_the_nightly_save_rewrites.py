"""The build door stops counting files the nightly save rewrites. 2026-12-15.

Found by Aether when the door refused every command on his seat at 3 AM with "something came in through a
window", and read cold on mine. The door asks git which tracked files changed since a work item opened, minus an
exempt list. Sleep and extract rewrite twelve files under docs/archives/ and LOADOUT.md, and the journal command
writes into journal/ where an auto-commit can briefly track them. None has an author at the door, so each false
alarm accused the house's own housekeeping and held the writer's whole shell.

Walk walk-7f2c421ef7f5, pinned here:
- Popper: try to break the fix, not only to check it works. A real code file must still be counted; a path that
  merely begins like an exempt one must still be counted.
- Breaker: the test reads the REAL exempt list, not a copy made agreeable. Only the repository root is pointed at a
  throwaway git repo so a real status can be taken.
- Peirce: the fix is safe whichever file tripped Aether's seat, because all three paths are regenerated or prose.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from divineos.core import work_item_doorman as door

REAL_EXEMPT_LIST = door.EXEMPT_LIST


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", *args],
        cwd=str(repo),
        check=True,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def repo(tmp_path, monkeypatch) -> Path:
    """A throwaway git repo with one tracked file in each place the door must tell apart."""
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "config", "user.email", "test@example.invalid")
    _git(tmp_path, "config", "user.name", "test")
    files = {
        "docs/archives/lessons.md": "lessons\n",
        "LOADOUT.md": "loadout\n",
        "journal/aria/entry.md": "entry\n",
        "src/real_code.py": "x = 1\n",
        "docs/archives_notes/code.py": "y = 2\n",
    }
    for rel, body in files.items():
        target = tmp_path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "start")
    monkeypatch.setattr(door, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(door, "EXEMPT_LIST", REAL_EXEMPT_LIST)
    return tmp_path


def _touch(repo: Path, rel: str) -> None:
    with (repo / rel).open("a", encoding="utf-8") as handle:
        handle.write("changed\n")


def test_the_nightly_files_do_not_trip_the_door(repo):
    for rel in ("docs/archives/lessons.md", "LOADOUT.md", "journal/aria/entry.md"):
        _touch(repo, rel)
    counted = door.dirty_code_paths()
    assert counted is not None
    assert counted == frozenset(), (
        f"the door still counts the house's own rewrites: {sorted(counted)}"
    )


def test_a_real_code_file_still_counts(repo):
    _touch(repo, "docs/archives/lessons.md")
    _touch(repo, "src/real_code.py")
    assert door.dirty_code_paths() == frozenset({"src/real_code.py"})


def test_a_path_that_only_begins_like_an_exempt_one_still_counts(repo):
    _touch(repo, "docs/archives_notes/code.py")
    assert door.dirty_code_paths() == frozenset({"docs/archives_notes/code.py"})


def test_the_real_list_names_the_three_paths():
    prefixes = door.load_exempt_prefixes()
    assert prefixes is not None
    for wanted in ("docs/archives/", "LOADOUT.md", "journal/"):
        assert wanted in prefixes, f"{wanted} is missing from scripts/work_item_exempt_paths.txt"


def test_the_list_says_what_docs_archives_really_holds():
    """Aether found a retired hook attic under docs/archives/, so 'files the house regenerates' was not the whole truth.

    The comment must say the attic is exempt because its scripts are retired and not run, and must say that
    LOADOUT.md is the one entry without a trailing slash. A comment that asserts a property is a test with no
    assertion until something runs against it, and this is that something.
    """
    text = REAL_EXEMPT_LIST.read_text(encoding="utf-8")
    assert "retired_hooks" in text, "the comment does not name the attic of retired hook scripts"
    assert "not run" in text, "the comment does not say why the attic's scripts are safe to exempt"
    assert "without a trailing slash" in text, (
        "the comment does not warn that LOADOUT.md is a bare prefix"
    )


def test_the_exempt_list_comment_no_longer_teaches_the_retired_rule():
    """The docstring said the list is shared with merge review; it has been the door's alone since 2026-09-29."""
    doc = door.load_exempt_prefixes.__doc__ or ""
    assert "ci_check_guardrail_trailer" not in doc
    assert "two consumers" not in doc
