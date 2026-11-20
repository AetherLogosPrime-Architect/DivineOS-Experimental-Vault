"""The change card reads a file's recent history, shows it with its sample size, and decides nothing.

Real git repositories in a temp folder, no mocks. Commit subjects are invented.
"""

import subprocess
from pathlib import Path

import pytest

from divineos.core import change_card as cc


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def _repo(tmp_path: Path, commits: list[tuple[str, list[str]]]) -> Path:
    """A repo whose branch 'origin/main' is the history of (subject, files touched) in order, oldest first."""
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "config", "user.email", "t@example.invalid")
    _git(tmp_path, "config", "user.name", "t")
    for i, (subject, files) in enumerate(commits):
        for f in files:
            p = tmp_path / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"{i}\n", encoding="utf-8")
            _git(tmp_path, "add", f)
        _git(tmp_path, "commit", "-q", "-m", subject)
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    return tmp_path


A = "src/divineos/core/alpha.py"
B = "src/divineos/core/beta.py"


def _many(n: int, files: list[str]) -> list[tuple[str, list[str]]]:
    return [(f"change {i}", files) for i in range(n)]


def test_counts_touches_and_fix_named_commits_for_a_file(tmp_path):
    repo = _repo(
        tmp_path,
        _many(20, [B])
        + [
            ("add alpha", [A]),
            ("fix alpha crash", [A]),
            ("tidy alpha", [A]),
            ("revert alpha", [A]),
        ],
    )
    card = cc.card_for([A, B], repo)
    by = {f.path: f for f in card.files}
    assert by[A].touches == 4 and by[A].fix_named == 2
    assert by[B].touches == 20 and by[B].fix_named == 0


def test_a_file_not_on_the_ref_is_new_here_never_a_zero_that_reads_as_quiet(tmp_path):
    """Aria's shape (a): a new, moved or split file has no merged history, which is not the same as quiet."""
    repo = _repo(tmp_path, _many(25, [A]))
    gone = "src/divineos/core/newly_split_out.py"
    card = cc.card_for([gone], repo)
    assert card.files[0].state == "not-on-ref"
    out = cc.render(card)
    assert "new here" in out and "touched by 0" not in out and "quiet in this window" not in out


def test_a_folder_is_never_read_as_a_quiet_file(tmp_path):
    """The walk's boundary finding: cat-file -e says yes for a folder, so it would have read as quiet."""
    repo = _repo(tmp_path, _many(25, [A]))
    card = cc.card_for(["src/divineos/core"], repo)
    assert card.files[0].state == "not-on-ref"


def test_a_file_on_the_ref_but_untouched_in_the_window_is_quiet_not_new(tmp_path):
    repo = _repo(tmp_path, [("old alpha", [A])] + _many(30, [B]))
    card = cc.card_for([A], repo, window=30)
    assert card.files[0].state == "quiet-in-window"
    assert "quiet in this window" in cc.render(card)


def test_fixture_is_not_a_fix_and_the_count_says_it_undercounts(tmp_path):
    """Aria's shape (b): a word-boundary match on fix, not a prefix, and the card says sentences without the word are missed."""
    repo = _repo(
        tmp_path,
        _many(20, [B])
        + [
            ("add a test fixture for alpha", [A]),
            ("the crash in alpha is repaired", [A]),
            ("alpha no longer hangs", [A]),
        ],
    )
    card = cc.card_for([A], repo)
    assert (
        card.files[0].fix_named == 1
    )  # only "repaired"; "fixture" is not a fix and the plain-sentence fix is missed
    assert "undercount" in cc.render(card)


def test_each_file_line_carries_its_own_sample_size(tmp_path):
    """Aria's shape (c): a count beside no sample size reads as a risk score."""
    out = cc.render(cc.card_for([A], _repo(tmp_path, _many(25, [A]))))
    assert "of the last 25" in out


def test_a_short_history_says_too_few_to_read(tmp_path):
    repo = _repo(tmp_path, _many(5, [A]))
    card = cc.card_for([A], repo)
    assert not card.readable and card.window == 5
    assert "Too few to read" in cc.render(card)


def test_a_long_enough_history_is_readable_and_prints_no_too_few_line(tmp_path):
    repo = _repo(tmp_path, _many(25, [A]))
    card = cc.card_for([A], repo)
    assert card.readable
    assert "Too few to read" not in cc.render(card)


def test_a_path_outside_the_history_scope_is_no_data_never_zero(tmp_path):
    repo = _repo(tmp_path, _many(25, [A]))
    card = cc.card_for(["docs/readme.md"], repo)
    assert card.files[0].state == "out-of-scope"
    out = cc.render(card)
    assert "no data" in out and "touched by 0" not in out


def test_the_window_limits_how_far_back_it_reads(tmp_path):
    repo = _repo(tmp_path, [("old alpha", [A])] + _many(30, [B]))
    card = cc.card_for([A], repo, window=30)
    assert card.files[0].touches == 0  # the touch is older than the window of thirty


def test_it_says_it_is_merged_history_only_and_not_wired(tmp_path):
    out = cc.render(cc.card_for([A], _repo(tmp_path, _many(25, [A]))))
    assert "merged" in out and "not wired" in out
    assert "not a verdict" in out or "not the same as a broken one" in out


def test_the_tip_date_of_the_ref_is_printed_so_a_stale_ref_shows(tmp_path):
    card = cc.card_for([A], _repo(tmp_path, _many(25, [A])))
    assert card.tip_date and card.tip_date in cc.render(card)


def test_an_unreadable_history_raises_and_is_never_an_empty_card(tmp_path):
    repo = _repo(tmp_path, _many(25, [A]))
    with pytest.raises(cc.CardError):
        cc.card_for([A], repo, ref="origin/no-such-branch")
