import json
import subprocess

import pytest

import hooks_off
import write_letter as w


def _settings(*commands):
    return json.dumps({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": c}]} for c in commands]}})


def _repo(tmp_path):
    repo = tmp_path / "house_checkout" / "main"
    (repo / ".claude").mkdir(parents=True)

    def git(*a):
        return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a],
                              capture_output=True, text=True, check=True).stdout.strip()

    def commit(text):
        (repo / ".claude" / "settings.json").write_text(text, encoding="utf-8")
        git("add", "-A")
        git("commit", "-qm", "c")
        return git("rev-parse", "HEAD")

    git("init", "-q", "-b", "trunk")
    base = commit(_settings("bash .claude/hooks/keep.sh", 'f="x/.claude/hooks/watcher.sh"; bash "$f"'))
    git("update-ref", "refs/remotes/origin/main", base)
    return repo, commit(_settings("bash .claude/hooks/keep.sh"))


def test_a_registration_that_leaves_is_named(tmp_path):
    repo, head = _repo(tmp_path)
    assert hooks_off.removed(repo, head) == ["watcher.sh"]


def test_could_not_look_is_not_nothing(tmp_path):
    repo, _ = _repo(tmp_path)
    with pytest.raises(OSError):
        hooks_off.removed(repo, "0" * 40)


def test_i_cannot_sign_without_naming_what_leaves(tmp_path):
    _, head = _repo(tmp_path)
    seat = tmp_path / "seat"
    (seat / "ledger").mkdir(parents=True)
    answers = tmp_path / "a.txt"
    answers.write_text("".join(f"{n}. yes\n" for n in range(1, 9)), encoding="utf-8")
    body = f"CONFIRMS: #7 at {head}. me"
    with pytest.raises(w.LetterRefused, match="watcher.sh"):
        w.check_verdict(body, str(answers), "notes only", seat)
    answers.write_text("".join(f"{n}. yes\n" for n in range(1, 8)) + "8. watcher.sh leaves; the router runs it\n", encoding="utf-8")
    w.check_verdict(body, str(answers), "notes only", seat)
