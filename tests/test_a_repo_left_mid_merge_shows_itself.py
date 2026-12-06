"""A repo left mid-merge shows itself, every tool call, until it is resolved (correction 474).

2026-12-05: `git cherry-pick` stopped on a conflict, I left the markers in a Python file for about ten minutes, and fifteen
Stop surfaces could not import it. Nothing told me the repo was mid-operation. The house already knows how to see the state
(`auto_commit._detect_mid_op`); this makes it say so to me. It only looks at files under the git folder, never at the
transcript, and it never refuses.
"""

import subprocess
from pathlib import Path

from divineos.core import mid_operation


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def _rev(repo: Path, name: str) -> str:
    return subprocess.run(
        ["git", "rev-parse", name], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


def _stop_on_conflict(repo: Path, commit: str) -> None:
    result = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t", "cherry-pick", commit],
        cwd=repo,
        capture_output=True,
    )
    assert result.returncode != 0, "the control needs a real conflict, and git did not stop"


def _repo_with_a_side_branch(tmp_path: Path) -> tuple[Path, str]:
    """A repository on main with a file changed two different ways, plus the commit that conflicts."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    (repo / "mod.py").write_text("value = 1\n", encoding="utf-8")
    _git(repo, "add", "mod.py")
    _git(repo, "commit", "-q", "-m", "base")
    _git(repo, "checkout", "-q", "-b", "other")
    (repo / "mod.py").write_text("value = 2\n", encoding="utf-8")
    _git(repo, "commit", "-q", "-am", "other side")
    other = _rev(repo, "HEAD")
    _git(repo, "checkout", "-q", "main")
    (repo / "mod.py").write_text("value = 3\n", encoding="utf-8")
    _git(repo, "commit", "-q", "-am", "main side")
    return repo, other


def _conflicted_repo(tmp_path: Path) -> Path:
    repo, other = _repo_with_a_side_branch(tmp_path)
    _stop_on_conflict(repo, other)
    return repo


def test_a_real_stopped_cherry_pick_is_named_with_its_unmerged_file(tmp_path):
    repo = _conflicted_repo(tmp_path)
    line = mid_operation.line_for(repo)
    assert line is not None
    assert "cherry-pick" in line
    assert "mod.py" in line


def test_a_worktree_stopped_on_a_conflict_is_named_too(tmp_path):
    """In a work copy made with `git worktree add`, `.git` is a FILE pointing at the real git folder, so a check that
    looks for `.git/CHERRY_PICK_HEAD` sees nothing there. Found by the council walk (Einstein, frame of reference)."""
    main, other = _repo_with_a_side_branch(tmp_path)
    work = tmp_path / "work"
    _git(main, "worktree", "add", "-q", "-b", "side", str(work), "main")
    _stop_on_conflict(work, other)
    assert (work / ".git").is_file(), "the control needs .git to be a pointer file"
    line = mid_operation.line_for(work)
    assert line is not None and "cherry-pick" in line and "mod.py" in line


def test_a_clean_repo_says_nothing(tmp_path):
    repo = tmp_path / "clean"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    assert mid_operation.line_for(repo) is None


def test_each_marker_is_named_in_plain_words(tmp_path):
    for marker, word in (
        ("MERGE_HEAD", "merge"),
        ("CHERRY_PICK_HEAD", "cherry-pick"),
        ("REVERT_HEAD", "revert"),
    ):
        repo = tmp_path / marker
        (repo / ".git").mkdir(parents=True)
        (repo / ".git" / marker).write_text("abc\n", encoding="utf-8")
        line = mid_operation.line_for(repo)
        assert line is not None and word in line, (marker, line)
    rebase = tmp_path / "rebase"
    (rebase / ".git" / "rebase-merge").mkdir(parents=True)
    line = mid_operation.line_for(rebase)
    assert line is not None and "rebase" in line


def test_the_line_gives_the_way_out_and_is_not_a_shout(tmp_path):
    repo = _conflicted_repo(tmp_path)
    line = mid_operation.line_for(repo)
    assert "abort" in line and "resolve" in line.lower()
    assert line != line.upper(), "the line is written in my own voice, not shouted"


def test_a_path_with_no_git_folder_says_nothing_and_does_not_crash(tmp_path):
    assert mid_operation.line_for(tmp_path / "nowhere") is None


def test_the_surface_speaks_and_never_refuses(tmp_path, monkeypatch):
    from divineos.core import hook_surfaces

    repo = _conflicted_repo(tmp_path)
    monkeypatch.setattr(hook_surfaces, "_checkout_root", lambda: repo)
    outcome = hook_surfaces.mid_operation_surface({"tool_name": "Write", "tool_input": {}})
    assert outcome is not None
    assert not outcome.refused
    assert "cherry-pick" in (outcome.output or "")


def test_the_surface_is_silent_in_a_clean_repo(tmp_path, monkeypatch):
    from divineos.core import hook_surfaces

    repo = tmp_path / "clean"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    monkeypatch.setattr(hook_surfaces, "_checkout_root", lambda: repo)
    assert hook_surfaces.mid_operation_surface({"tool_name": "Write", "tool_input": {}}) is None


def test_the_surface_is_registered_on_the_pre_tool_use_router():
    from divineos.core import hook_surfaces
    from divineos.core.hook_router import registered

    hook_surfaces.install()
    assert "mid_operation" in registered("PreToolUse")
