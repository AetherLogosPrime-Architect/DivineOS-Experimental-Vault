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


def _stopped_work_copy(main: Path, other: str, tmp_path: Path, name: str) -> Path:
    work = tmp_path / name
    _git(main, "worktree", "add", "-q", "-b", name, str(work), "main")
    _stop_on_conflict(work, other)
    return work


def test_a_stopped_work_copy_is_named_from_a_clean_main_checkout(tmp_path):
    """Aether, 2026-12-05: every stop happened in a work copy while the session's own checkout was clean."""
    main, other = _repo_with_a_side_branch(tmp_path)
    _stopped_work_copy(main, other, tmp_path, "w-stamp")
    line = mid_operation.line_for(main)
    assert line is not None
    assert "w-stamp" in line and "cherry-pick" in line and "mod.py" in line


def test_two_stopped_work_copies_are_both_named(tmp_path):
    main, other = _repo_with_a_side_branch(tmp_path)
    _stopped_work_copy(main, other, tmp_path, "w-one")
    _stopped_work_copy(main, other, tmp_path, "w-two")
    line = mid_operation.line_for(main)
    assert line is not None and "w-one" in line and "w-two" in line


def test_a_clean_main_with_a_clean_work_copy_says_nothing(tmp_path):
    main, _other = _repo_with_a_side_branch(tmp_path)
    _git(main, "worktree", "add", "-q", "-b", "w-clean", str(tmp_path / "w-clean"), "main")
    assert mid_operation.line_for(main) is None


def test_a_session_inside_a_work_copy_sees_the_main_checkout_stopping_too(tmp_path):
    main, other = _repo_with_a_side_branch(tmp_path)
    work = tmp_path / "w-clean"
    _git(main, "worktree", "add", "-q", "-b", "w-clean", str(work), "main")
    _stop_on_conflict(main, other)
    line = mid_operation.line_for(work)
    assert line is not None and "cherry-pick" in line and "mod.py" in line


def test_a_file_added_with_its_markers_still_in_it_is_named(tmp_path):
    """After `git add` git stops counting the file as unmerged, so the diff names nothing; the text search still shows it."""
    repo = _conflicted_repo(tmp_path)
    _git(repo, "add", "mod.py")
    assert (repo / "mod.py").read_text(encoding="utf-8").count("<<<<<<<") == 1, (
        "the control needs markers left in"
    )
    line = mid_operation.line_for(repo)
    assert line is not None and "mod.py" in line


def test_a_work_copy_whose_folder_is_gone_does_not_crash_the_line(tmp_path):
    import shutil

    main, other = _repo_with_a_side_branch(tmp_path)
    work = _stopped_work_copy(main, other, tmp_path, "w-gone")
    shutil.rmtree(work)
    mid_operation.line_for(
        main
    )  # must not raise; whether it names the leftover admin folder is not asserted


def _age_the_marker(main: Path, name: str, days: float) -> None:
    import os
    import time

    marker = main / ".git" / "worktrees" / name / "CHERRY_PICK_HEAD"
    assert marker.exists(), "the control needs the work copy's real marker file"
    old = time.time() - days * 86400
    os.utime(marker, (old, old))


def test_old_stopped_work_copies_are_counted_not_listed(tmp_path):
    """Run on my real folder 2026-12-05: 13 old scratch copies sat stopped on a merge from days ago. Naming all of them on
    every tool call would be wallpaper, so old ones are one count; nothing else is lost."""
    main, other = _repo_with_a_side_branch(tmp_path)
    for name in ("w-old-one", "w-old-two"):
        _stopped_work_copy(main, other, tmp_path, name)
        _age_the_marker(main, name, 5)
    line = mid_operation.line_for(main)
    assert line is not None, (
        "old stopped copies must still be said once, silence is not the same as clean"
    )
    assert "w-old-one" not in line and "w-old-two" not in line
    assert "2 older" in line


def test_a_fresh_stopped_copy_is_named_beside_old_ones(tmp_path):
    main, other = _repo_with_a_side_branch(tmp_path)
    _stopped_work_copy(main, other, tmp_path, "w-old")
    _age_the_marker(main, "w-old", 5)
    _stopped_work_copy(main, other, tmp_path, "w-fresh")
    line = mid_operation.line_for(main)
    assert "w-fresh" in line and "w-old" not in line and "1 older" in line


def test_the_line_costs_no_git_call_for_old_copies(tmp_path, monkeypatch):
    main, other = _repo_with_a_side_branch(tmp_path)
    _stopped_work_copy(main, other, tmp_path, "w-old")
    _age_the_marker(main, "w-old", 5)
    calls = []
    real = mid_operation._git_lines
    monkeypatch.setattr(
        mid_operation, "_git_lines", lambda *a, **k: calls.append(a) or real(*a, **k)
    )
    mid_operation.line_for(main)
    assert calls == [], "an old copy is counted from its marker file alone, with no git call"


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
