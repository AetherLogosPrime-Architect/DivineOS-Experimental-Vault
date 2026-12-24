import subprocess

import stack_test as s


def test_an_extracted_tree_can_be_asked_what_it_tracks(tmp_path):
    repo = tmp_path / "repo"
    (repo / "mansion").mkdir(parents=True)
    (repo / "mansion" / "note.txt").write_text("x", encoding="utf-8")
    git = lambda *a: subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True,
                                    capture_output=True)
    git("init", "-q"), git("add", "-A"), git("commit", "-qm", "x")
    s.extract_whole(repo, "HEAD", tmp_path / "out")
    got = subprocess.run(["git", "-C", str(tmp_path / "out"), "ls-files", "mansion"], capture_output=True, text=True)
    assert got.returncode == 0 and "mansion/note.txt" in got.stdout


def test_a_very_long_file_list_is_handed_over_in_a_file(tmp_path):
    # 2026-12-24: every test file of the house at once is past Windows' command line (WinError 206).
    files = [f"tests/test_a_rather_long_name_number_{i:05d}.py" for i in range(2000)]
    args = s.file_args(files, tmp_path)
    assert len(args) == 1 and args[0].startswith("@")
    assert __import__('pathlib').Path(args[0][1:]).read_text(encoding="utf-8").split("\n") == files
    assert s.file_args(files[:3], tmp_path) == files[:3]


def test_a_short_engine_address_is_made_whole(tmp_path, monkeypatch):
    (tmp_path / "py.exe").write_text("")
    monkeypatch.chdir(tmp_path)
    assert s.full_python("py.exe") == str((tmp_path / "py.exe").resolve())
    assert s.full_python("python") == "python"
