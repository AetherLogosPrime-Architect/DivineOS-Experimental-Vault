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
