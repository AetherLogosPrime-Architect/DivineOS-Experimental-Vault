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


def test_a_doc_on_main_that_quotes_marker_lines_is_not_a_conflict_in_a_whole_tree_extract(repo, tmp_path, capsys):
    # the real case: workbench/pr293_guardrail_conflicts.md on main quotes marker lines as text; a whole-tree
    # extract flagged it and the tool called a clean merge a CONFLICT
    commit(repo, {"docs/about_conflicts.md": "example:\n<<<<<<< HEAD\nmine\n=======\ntheirs\n>>>>>>> other\n"}, "doc quotes markers")
    head = _branch(repo, "feat", {"new.py": "z = 1\n"})
    assert cm.main([str(repo), "main", head, "--extract", str(tmp_path / "out"), "--paths", "."]) == 0
    assert "files with raw conflict markers: 0" in capsys.readouterr().out
    # and without a base the old behaviour (every file counts) is still there
    result = cm.merge_check(repo, "main", head)
    assert len(cm.extract(repo, result.tree, tmp_path / "out2", ["."])) == 1


def test_a_real_conflict_in_a_whole_tree_extract_is_still_found(repo, tmp_path, capsys):
    # nested on purpose: a path with a slash must still match what git reports
    commit(repo, {"docs/about_conflicts.md": "<<<<<<< HEAD\nm\n=======\nt\n>>>>>>> o\n", "src/pkg/m.py": "x = 1\n"}, "doc quotes markers")
    head = _branch(repo, "feat", {"src/pkg/m.py": "x = 2\n"})
    commit(repo, {"src/pkg/m.py": "x = 3\n"}, "main edits the same line")
    assert cm.main([str(repo), "main", head, "--extract", str(tmp_path / "out"), "--paths", "."]) == 1
    out = capsys.readouterr().out
    assert "CONFLICT (" in out and "m.py" in out
    assert "files with raw conflict markers: 1" in out and "about_conflicts" not in out.split("raw conflict markers")[1]


def test_if_git_cannot_say_what_changed_every_file_counts(repo, tmp_path, monkeypatch):
    commit(repo, {"docs/about_conflicts.md": "<<<<<<< HEAD\nm\n=======\nt\n>>>>>>> o\n"}, "doc quotes markers")
    head = _branch(repo, "feat", {"new.py": "z = 1\n"})
    result = cm.merge_check(repo, "main", head)
    monkeypatch.setattr(cm, "changed_files", lambda *a, **k: None)
    assert len(cm.extract(repo, result.tree, tmp_path / "out", ["."], base="main")) == 1


def test_a_base_git_does_not_know_makes_every_file_count_not_none(repo, tmp_path):
    commit(repo, {"docs/about_conflicts.md": "<<<<<<< HEAD\nm\n=======\nt\n>>>>>>> o\n"}, "doc quotes markers")
    head = _branch(repo, "feat", {"new.py": "z = 1\n"})
    result = cm.merge_check(repo, "main", head)
    assert cm.changed_files(repo, "0" * 40, result.tree) is None
    assert len(cm.extract(repo, result.tree, tmp_path / "out", ["."], base="0" * 40)) == 1


def test_net_of_base_does_not_list_a_change_main_already_has(repo, capsys):
    # the real mistake (#876): the branch changes a.py, and main ALSO got the same change another way. Against the
    # merge base the PR looks like it changes a.py; net of main it does not, and only its new file is left.
    head = _branch(repo, "feat", {"a.py": "x = 2\n", "added_by_pr.py": "z = 1\n"})
    commit(repo, {"a.py": "x = 2\n"}, "main gets the same change by another route")
    assert cm.main([str(repo), "main", head, "--net"]) == 0
    out = capsys.readouterr().out
    assert "added_by_pr.py" in out and "a.py |" not in out.replace("added_by_pr.py", "")


def test_net_of_base_says_so_when_main_has_all_of_it(repo, capsys):
    head = _branch(repo, "feat", {"a.py": "x = 2\n"})
    commit(repo, {"a.py": "x = 2\n"}, "main gets the same change by another route")
    assert cm.main([str(repo), "main", head, "--net"]) == 0
    assert "nothing (main already has all of it)" in capsys.readouterr().out


def test_net_is_off_unless_asked(repo, capsys):
    head = _branch(repo, "feat", {"new.py": "z = 1\n"})
    cm.main([str(repo), "main", head])
    assert "NET OF" not in capsys.readouterr().out
