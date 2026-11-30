"""scripts/scan_vault_push.py: before a push to the public vault, print which credential SHAPES appear on the lines the
push ADDS. A spyglass, not a gate: it prints, it never blocks, and its exit code is always 0.

Design: docs/drafts/a_vault_push_looks_at_what_it_carries_draft_2026-11-30.md, walks bdb38eef4335, c201930ce44c and
5f10d81e4319. Every planted value is built from parts at test time so no credential-shaped literal sits in this file
(the redactor's shape reader is run over this file by another test).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(_SCRIPTS_DIR))

import scan_vault_push as scan  # noqa: E402


def _github_token() -> str:
    return "gh" + "p_" + "q" * 36


def _anthropic_key() -> str:
    return "sk-" + "ant-" + "Z" * 30


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        [
            "git",
            "-c",
            "user.name=t",
            "-c",
            "user.email=t@example.invalid",
            "-c",
            "commit.gpgsign=false",
            *args,
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return done.stdout.strip()


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "a repo with spaces"
    r.mkdir()
    _git(r, "init", "-q", "-b", "main")
    return r


def _commit(repo: Path, name: str, text: str, msg: str = "c") -> str:
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    _git(repo, "add", "--", name)
    _git(repo, "commit", "-q", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


def _report(repo: Path, rev_args: list[str], **kw) -> scan.Report:
    return scan.scan(repo, rev_args, **kw)


def test_a_planted_token_added_by_a_commit_is_found_with_file_and_line_and_masked(repo):
    base = _commit(repo, "notes.txt", "one\ntwo\n")
    tok = _github_token()
    sha = _commit(repo, "notes.txt", "one\ntwo\nkey = " + tok + "\n")
    report = _report(repo, [f"{base}..{sha}"])
    assert len(report.hits) == 1
    hit = report.hits[0]
    assert hit.path == "notes.txt" and hit.line == 3 and hit.commit.startswith(sha[:8])
    assert "github-token" in hit.names
    text = scan.render(report)
    assert tok not in text
    assert hit.masked and len(hit.masked.rstrip("*")) <= len(tok) // 4


def test_a_long_matched_span_never_shows_more_than_eight_characters(repo):
    # Found by the first real run: a truncated key header matched a span of ~1,000 characters, a quarter of which is
    # a hundred-odd characters of whatever followed the header. The quarter rule needs a ceiling.
    long_token = "gh" + "p_" + "q" * 500
    sha = _commit(repo, "long.txt", "k " + long_token + "\n")
    report = _report(repo, [sha])
    assert len(report.hits) == 1
    assert len(report.hits[0].masked.rstrip("*")) <= 8
    assert long_token[:20] not in scan.render(report)


def test_a_token_on_a_line_a_commit_removes_is_not_reported(repo):
    tok = _github_token()
    first = _commit(repo, "a.txt", "key " + tok + "\n")
    second = _commit(repo, "a.txt", "gone\n")
    assert _report(repo, [f"{first}..{second}"]).hits == []


def test_a_token_added_in_a_merge_itself_is_found(repo):
    _commit(repo, "base.txt", "base\n")
    _git(repo, "checkout", "-q", "-b", "side")
    _commit(repo, "side.txt", "side\n")
    _git(repo, "checkout", "-q", "main")
    _commit(repo, "main.txt", "main\n")
    # a merge whose own resolution adds the token on a line neither parent had
    _git(repo, "merge", "--no-commit", "--no-ff", "-q", "side")
    (repo / "resolved.txt").write_text("secret " + _github_token() + "\n", encoding="utf-8")
    _git(repo, "add", "resolved.txt")
    _git(repo, "commit", "-q", "-m", "merge")
    merge = _git(repo, "rev-parse", "HEAD")
    report = _report(repo, [merge, "--not", merge + "^1", merge + "^2"])
    assert any("github-token" in h.names for h in report.hits)


def test_a_root_commit_is_walked_against_the_empty_tree(repo):
    sha = _commit(repo, "first.txt", "tok " + _github_token() + "\n")
    report = _report(repo, [sha])
    assert [h.path for h in report.hits] == ["first.txt"]


def test_an_empty_range_says_nothing_carried_and_no_verdict_word(repo):
    sha = _commit(repo, "a.txt", "x\n")
    report = _report(repo, [f"{sha}..{sha}"])
    text = scan.render(report)
    assert report.commits_examined == 0
    assert "nothing carried" in text.lower()


def test_one_value_matching_two_shapes_is_one_hit_listing_both_names_provider_first(repo):
    sha = _commit(repo, "k.txt", "key = " + _anthropic_key() + "\n")
    report = _report(repo, [sha])
    assert len(report.hits) == 1
    names = report.hits[0].names
    assert "anthropic-api-key" in names and "openai-api-key" in names
    assert names.index("anthropic-api-key") < names.index("openai-api-key")


def test_an_openai_shape_inside_an_ordinary_word_is_dropped_and_counted(repo):
    sha = _commit(
        repo,
        "words.txt",
        "the risk-adjusted-return-calculation and a task-force-related-documents-folder\n",
    )
    report = _report(repo, [sha])
    assert report.hits == []
    assert report.dropped_as_ordinary_words >= 2


def test_a_file_name_with_a_space_and_a_non_ascii_name_are_reported_as_themselves(repo):
    _commit(repo, "my notes/zürich note.txt", "k " + _github_token() + "\n")
    report = _report(repo, ["HEAD"])
    assert [h.path for h in report.hits] == ["my notes/zürich note.txt"]


def test_a_binary_file_is_counted_as_skipped_not_silently_ignored(repo):
    (repo / "blob.bin").write_bytes(bytes(range(256)) * 4)
    _git(repo, "add", "blob.bin")
    _git(repo, "commit", "-q", "-m", "bin")
    report = _report(repo, ["HEAD"])
    assert report.binary_files_skipped == 1
    assert "binary" in scan.render(report).lower()


def test_emails_and_phone_numbers_are_counted_by_shape_with_names_only(repo):
    text = "write someone@example.invalid or call 555-123-4567\n"
    sha = _commit(repo, "c.txt", text)
    report = _report(repo, [sha])
    assert report.personal_counts.get("email") == 1 and report.personal_counts.get("phone") == 1
    out = scan.render(report)
    assert "someone@example.invalid" not in out and "555-123-4567" not in out


def test_his_own_address_is_not_counted_when_configured_and_another_is(repo, tmp_path):
    mine = tmp_path / "his_address.txt"
    mine.write_text("him@example.invalid\n", encoding="utf-8")
    sha = _commit(repo, "c.txt", "him@example.invalid and other@example.invalid\n")
    report = _report(repo, [sha], his_address_file=mine)
    assert report.personal_counts.get("email") == 1


def test_with_no_address_configured_every_email_is_counted_and_it_says_so(repo, tmp_path):
    sha = _commit(repo, "c.txt", "him@example.invalid\n")
    report = _report(repo, [sha], his_address_file=tmp_path / "missing.txt")
    assert report.personal_counts.get("email") == 1
    assert "no address" in scan.render(report).lower()


def test_the_function_control_must_find_its_own_planted_token_or_it_says_could_not_look(
    repo, monkeypatch
):
    sha = _commit(repo, "a.txt", "plain\n")
    monkeypatch.setattr(scan, "secret_spans_in", lambda text: [])
    report = _report(repo, [sha])
    assert report.control_ok is False
    out = scan.render(report)
    assert "could not look" in out.lower()


def test_the_walk_control_finds_a_planted_token_in_a_real_throwaway_commit():
    # the end-to-end control the script runs on itself: a throwaway repo, one commit adding the planted token
    assert scan.walk_control() is True


def test_the_output_has_no_verdict_word_and_ends_on_the_decision_line(repo):
    sha = _commit(repo, "a.txt", "plain words only\n")
    out = scan.render(_report(repo, [sha]))
    for word in ("clean", "all clear", "passed", "safe to push"):
        assert word not in out.lower()
    assert out.rstrip().splitlines()[-1].lower().startswith("the push has not happened")


def test_the_cannot_see_section_is_printed_every_time_even_with_no_hits(repo):
    sha = _commit(repo, "a.txt", "plain\n")
    out = scan.render(_report(repo, [sha])).lower()
    assert "cannot see" in out and "bare password" in out


def test_a_known_fixture_file_is_still_printed_marked_as_a_known_fixture(repo):
    sha = _commit(repo, "tests/test_secret_redactor.py", "fake = " + _github_token() + "\n")
    report = _report(repo, [sha])
    assert len(report.hits) == 1 and report.hits[0].known_fixture is True
    assert "known fixture" in scan.render(report).lower()


def test_a_budget_that_stops_early_says_how_many_of_how_many(repo):
    for i in range(5):
        _commit(repo, f"f{i}.txt", f"{i}\n")
    report = _report(repo, ["HEAD"], max_commits=2)
    assert report.commits_examined == 2 and report.commits_total == 5
    text = scan.render(report)
    assert "2 of 5" in text
    # the Breaker's finding, found by hollowing: the early stop is the FIRST line, in capitals, above the summary
    # (the summary line carries the same numbers, so only the first line proves the banner itself)
    assert text.splitlines()[0].startswith("STOPPED EARLY")


def test_a_megabyte_line_and_a_token_at_the_very_start_and_end_of_a_line(repo):
    tok = _github_token()
    long_line = "x" * 1_000_000
    sha = _commit(repo, "big.txt", tok + " " + long_line + " " + tok + "\n")
    report = _report(repo, [sha])
    assert len(report.hits) >= 1


def test_the_script_runs_as_a_command_prints_its_summary_and_exits_zero_with_hits(repo, tmp_path):
    sha = _commit(repo, "a.txt", "k " + _github_token() + "\n")
    done = subprocess.run(
        [sys.executable, str(_SCRIPTS_DIR / "scan_vault_push.py"), "--repo", str(repo), sha],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert done.returncode == 0
    assert "the push has not happened" in done.stdout.lower()
    assert _github_token() not in done.stdout


def test_a_bad_repo_still_exits_zero_and_says_it_could_not_look(tmp_path):
    done = subprocess.run(
        [
            sys.executable,
            str(_SCRIPTS_DIR / "scan_vault_push.py"),
            "--repo",
            str(tmp_path / "nope"),
            "HEAD",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert done.returncode == 0
    assert "could not look" in done.stdout.lower()
