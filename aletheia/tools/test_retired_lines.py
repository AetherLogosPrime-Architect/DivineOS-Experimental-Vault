import subprocess

import retired_lines as r

SKIP_LINE = 'print("work that answers none of these may stay unbound here")'


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example", *a], check=True, capture_output=True)


def commit(repo, text, message):
    (repo / "door.py").write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def test_a_line_a_window_took_out_is_found_and_a_plain_new_line_is_not(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    commit(tmp_path, "x = 1\n", "start")
    git(tmp_path, "checkout", "-q", "-b", "window")
    commit(tmp_path, f"x = 1\n{SKIP_LINE}\n", "window has the skip")
    commit(tmp_path, "x = 1\n", "window takes the skip out")
    git(tmp_path, "checkout", "-q", "main")
    git(tmp_path, "checkout", "-q", "-b", "job")
    commit(tmp_path, f'x = 1\n{SKIP_LINE}\nbrand_new_line_nobody_ever_had = "forty characters or more here"\n', "job")
    hits = r.retired(tmp_path, "job", {"w": "window"}, base="main")
    assert [(h[0], h[2]) for h in hits] == [("w", SKIP_LINE)]


def test_tests_and_short_lines_are_left_out(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    commit(tmp_path, "x = 1\n", "start")
    git(tmp_path, "checkout", "-q", "-b", "job")
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "t.py").write_text("a_very_long_line_in_a_test_file_that_should_be_skipped = 1\n", encoding="utf-8")
    commit(tmp_path, "x = 1\ny = 2\n", "job")
    assert r.added_lines(tmp_path, "main", "job") == []
