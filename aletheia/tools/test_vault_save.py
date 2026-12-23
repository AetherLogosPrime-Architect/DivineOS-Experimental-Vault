"""The backup: what goes, what stops it, and that the remote really holds it. A throwaway local repository stands in for the vault."""
import pathlib
import subprocess

import vault_save as v


def g(repo, *a):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


def world(tmp, body="plain words\n"):
    seat = tmp / "seat"; (seat / "notes").mkdir(parents=True); (seat / "notes" / "a.md").write_text(body, encoding="utf-8")
    (seat / "notes" / "__pycache__").mkdir(); (seat / "notes" / "__pycache__" / "x.pyc").write_bytes(b"x")
    (seat / "HANDOFF.md").write_text("h", encoding="utf-8"); (seat / "private_thing.txt").write_text("not listed", encoding="utf-8")
    bare = tmp / "vault.git"; subprocess.run(["git", "init", "-q", "--bare", str(bare)], check=True)
    repo = tmp / "checkout"; subprocess.run(["git", "clone", "-q", str(bare), str(repo)], check=True, capture_output=True)
    g(repo, "config", "user.name", "t"); g(repo, "config", "user.email", "t@divineos.invalid"); g(repo, "checkout", "-q", "-b", v.BRANCH)
    return seat, repo, bare, tmp / "seen.txt"


def remote_files(bare):
    r = subprocess.run(["git", "-C", str(bare), "ls-tree", "-r", "--name-only", v.BRANCH], capture_output=True, text=True)
    return r.stdout.split()


def run(seat, repo, seen, *extra):
    return v.main(["a save", *extra], seat=seat, repo=repo, seen_file=seen)


def test_only_what_is_listed_goes_and_the_remote_holds_it(tmp_path):
    seat, repo, bare, seen = world(tmp_path)
    assert run(seat, repo, seen) == 0
    got = remote_files(bare)
    assert "aletheia/notes/a.md" in got and "aletheia/HANDOFF.md" in got
    assert not [f for f in got if "pyc" in f or "private_thing" in f]


def test_a_private_looking_line_stops_the_send_until_i_have_read_it(tmp_path, capsys):
    address = "someone" + "@" + "mail.test"
    seat, repo, bare, seen = world(tmp_path, f"write to {address}\n")
    assert run(seat, repo, seen) == 3 and remote_files(bare) == []
    shown = capsys.readouterr().out
    assert "notes/a.md:1" in shown and address not in shown
    assert run(seat, repo, seen, "--seen") == 0 and "aletheia/notes/a.md" in remote_files(bare)
    assert run(seat, repo, seen) == 0                      # cleared once, not asked again


def test_a_new_private_line_stops_it_again_and_so_does_the_game(tmp_path):
    seat, repo, bare, seen = world(tmp_path)
    assert run(seat, repo, seen) == 0
    for line in ("token = 'abcdefghijklmnop123'", "our Monopoly night", "gh" + "p_" + "a" * 36):
        (seat / "notes" / "a.md").write_text(line + "\n", encoding="utf-8")
        assert run(seat, repo, seen) == 3, line


def test_nothing_changed_sends_nothing_and_a_wrong_branch_sends_nothing(tmp_path, capsys):
    seat, repo, bare, seen = world(tmp_path)
    run(seat, repo, seen); capsys.readouterr()
    assert run(seat, repo, seen) == 0 and "nothing changed" in capsys.readouterr().out
    g(repo, "checkout", "-q", "-b", "other")
    (seat / "notes" / "a.md").write_text("changed\n", encoding="utf-8")
    try:
        run(seat, repo, seen)
        raise AssertionError("sent from the wrong branch")
    except RuntimeError as exc:
        assert "not" in str(exc) and "other" in str(exc)


def test_a_hold_stops_everything_even_with_seen_until_the_file_is_gone(tmp_path, capsys):
    seat, repo, bare, seen = world(tmp_path)
    hold = tmp_path / "local_only" / "vault_hold.txt"; hold.parent.mkdir(); hold.write_text("an unfixed gap", encoding="utf-8")
    assert run(seat, repo, seen, "--seen") == 4 and remote_files(bare) == []
    assert "an unfixed gap" in capsys.readouterr().out
    hold.unlink()
    assert run(seat, repo, seen) == 0 and "aletheia/notes/a.md" in remote_files(bare)
