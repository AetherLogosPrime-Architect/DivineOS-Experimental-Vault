"""Tests for house_git.py against a REAL small repo; each names the mistake it pins."""
import os
import pathlib
import subprocess
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import house_git as hg  # noqa: E402


@pytest.fixture()
def repo(tmp_path):
    r = tmp_path / "r"
    r.mkdir()
    subprocess.run(["git", "-C", str(r), "init", "-q", "-b", "main"], check=True)
    (r / "a.txt").write_text("hello\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(r), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(r), "-c", "user.name=t", "-c", "user.email=t@e.invalid", "commit", "-q", "-m", "c0"], check=True)
    return r


def test_it_reads_a_repo_it_is_not_standing_in(repo):
    code, out, _ = hg.run(["show", "HEAD:a.txt"], repo=repo)
    assert code == 0 and out == "hello\n"


def test_it_never_moves_the_folder_it_is_in(repo):
    before = os.getcwd()
    hg.run(["log", "--oneline"], repo=repo)
    assert os.getcwd() == before


def test_a_verb_that_writes_is_refused_and_says_so(repo):
    for verb in ("checkout", "reset", "commit", "push", "clean", "worktree"):
        code, _, err = hg.run([verb], repo=repo)
        assert code == 2 and "not a read-only verb" in err


def test_no_arguments_is_refused(repo):
    assert hg.run([], repo=repo)[0] == 2


def test_the_default_repo_is_the_house_checkout_main():
    assert hg.HOUSE.parts[-2:] == ("house_checkout", "main")


def test_a_failing_git_command_returns_its_own_status(repo):
    code, _, _ = hg.run(["cat-file", "-t", "0" * 40], repo=repo)
    assert code != 0
