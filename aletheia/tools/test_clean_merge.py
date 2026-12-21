"""Tests for clean_merge, against REAL small git repos. Run: <venv python> -m pytest -q aletheia_seat/tools/test_clean_merge.py
Each test names the real mistake it pins."""
import pathlib
import subprocess
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import clean_merge as cm  # noqa: E402


def sh(repo, *a):
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@e.invalid", *a], capture_output=True, text=True, check=True).stdout.strip()


def commit(repo, files, msg):
    for name, text in files.items():
        f = repo / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    sh(repo, "add", "-A")
    sh(repo, "commit", "-q", "-m", msg)
    return sh(repo, "rev-parse", "HEAD")


@pytest.fixture()
def repo(tmp_path):
    r = tmp_path / "r"
    r.mkdir()
    sh(r, "init", "-q", "-b", "main")
    commit(r, {"a.py": "x = 1\n", "b.py": "y = 1\n"}, "c0")
    return r


def _branch(repo, name, files):
    sh(repo, "checkout", "-q", "-b", name, "main")
    head = commit(repo, files, name)
    sh(repo, "checkout", "-q", "main")
    return head


def test_a_disjoint_change_is_clean(repo):
    head = _branch(repo, "feat", {"new.py": "z = 1\n"})
    commit(repo, {"b.py": "y = 2\n"}, "main moves on")
    result = cm.merge_check(repo, "main", head)
    assert result.state == "CLEAN" and result.exit_code == 0 and result.tree and not result.conflicts


def test_two_changes_to_one_line_are_a_conflict_with_the_file_named(repo):
    # 2026-12-21: two pull requests really conflicted and I had written "merges clean"
    head = _branch(repo, "feat", {"a.py": "x = 2\n"})
    commit(repo, {"a.py": "x = 3\n"}, "main edits the same line")
    result = cm.merge_check(repo, "main", head)
    assert result.state == "CONFLICT" and result.exit_code == 1
    assert any("a.py" in c for c in result.conflicts), result.conflicts


def test_a_head_that_does_not_exist_is_could_not_tell_never_clean(repo):
    result = cm.merge_check(repo, "main", "0" * 40)
    assert result.state == "UNKNOWN" and result.exit_code == 2 and not result.clean


def test_a_folder_that_is_not_a_repository_is_could_not_tell(tmp_path):
    result = cm.merge_check(tmp_path, "main", "abc")
    assert result.state == "UNKNOWN" and not result.clean


def test_the_pipe_trap_is_what_this_tool_exists_to_avoid(repo):
    # the exact mistake: take git's output through `| head -1` and read the pipeline's status. It says 0 for a
    # conflicting merge; this tool must not.
    head = _branch(repo, "feat", {"a.py": "x = 2\n"})
    commit(repo, {"a.py": "x = 3\n"}, "main edits the same line")
    trap = subprocess.run(
        ["bash", "-c", f'git -C "{repo.as_posix()}" merge-tree --write-tree main {head} | head -1 >/dev/null; echo ${{PIPESTATUS[1]}}'],
        capture_output=True, text=True,
    ).stdout.strip()
    if trap:  # where bash exists: the trap really does report success for this conflict
        assert trap == "0", "the pipeline's status is head's, not git's: that is the trap"
    assert cm.merge_check(repo, "main", head).state == "CONFLICT"


def test_exit_zero_with_a_conflict_line_is_still_a_conflict(repo, monkeypatch):
    # believe the louder of git's two voices
    class Done:
        returncode = 0
        stdout = "a" * 40 + "\nCONFLICT (content): Merge conflict in a.py\n"
        stderr = ""
    monkeypatch.setattr(cm, "_git", lambda *a, **k: Done())
    assert cm.merge_check(repo, "main", "x").state == "CONFLICT"


def test_exit_one_with_no_named_file_is_still_a_conflict(repo, monkeypatch):
    class Done:
        returncode = 1
        stdout = "a" * 40 + "\n"
        stderr = ""
    monkeypatch.setattr(cm, "_git", lambda *a, **k: Done())
    assert cm.merge_check(repo, "main", "x").state == "CONFLICT"


def test_exit_zero_with_no_tree_is_could_not_tell(repo, monkeypatch):
    class Done:
        returncode = 0
        stdout = ""
        stderr = ""
    monkeypatch.setattr(cm, "_git", lambda *a, **k: Done())
    assert cm.merge_check(repo, "main", "x").state == "UNKNOWN"


def test_an_unexpected_exit_status_is_could_not_tell(repo, monkeypatch):
    class Done:
        returncode = 128
        stdout = ""
        stderr = "fatal: bad object"
    monkeypatch.setattr(cm, "_git", lambda *a, **k: Done())
    result = cm.merge_check(repo, "main", "x")
    assert result.state == "UNKNOWN" and "128" in result.detail


def test_extracting_a_conflicting_merge_finds_the_raw_markers(repo, tmp_path):
    # the second door: even with the exit status ignored, the files themselves show the conflict
    head = _branch(repo, "feat", {"a.py": "x = 2\n"})
    commit(repo, {"a.py": "x = 3\n"}, "main edits the same line")
    result = cm.merge_check(repo, "main", head)
    bad = cm.extract(repo, result.tree, tmp_path / "out", ["a.py", "b.py"])
    assert len(bad) == 1 and bad[0].endswith("a.py")


def test_extracting_a_clean_merge_finds_no_markers_and_the_files_are_there(repo, tmp_path):
    head = _branch(repo, "feat", {"new.py": "z = 1\n"})
    result = cm.merge_check(repo, "main", head)
    assert cm.extract(repo, result.tree, tmp_path / "out", ["a.py", "new.py"]) == []
    assert (tmp_path / "out" / "new.py").read_text(encoding="utf-8") == "z = 1\n"


def test_a_line_of_equals_signs_in_a_markdown_underline_is_not_a_marker(tmp_path):
    (tmp_path / "doc.md").write_text("Title\n=====\ntext\n", encoding="utf-8")  # five, not seven
    assert cm.markers_in(tmp_path) == []
    (tmp_path / "doc.md").write_text("Title\n=======\ntext\n", encoding="utf-8")  # seven alone IS a marker line
    assert len(cm.markers_in(tmp_path)) == 1


def test_the_command_line_exit_codes(repo, capsys):
    clean = _branch(repo, "ok", {"new.py": "z = 1\n"})
    bad = _branch(repo, "bad", {"a.py": "x = 2\n"})
    commit(repo, {"a.py": "x = 3\n"}, "main edits the same line")
    assert cm.main([str(repo), "main", clean]) == 0
    assert cm.main([str(repo), "main", bad]) == 1
    assert cm.main([str(repo), "main", "0" * 40]) == 2
    out = capsys.readouterr().out
    assert "CLEAN tree=" in out and "CONFLICT (" in out and "COULD NOT TELL" in out
