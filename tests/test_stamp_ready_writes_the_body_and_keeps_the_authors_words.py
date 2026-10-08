"""Stamping writes the trailer into the PR body, keeps what the author wrote, and never touches history.

Aria's cold read of the retirement, 2026-10-07: the pin for the half that stays
passed on comments alone, so it would have stayed green with the body-writing
deleted. These drive the real command with a fake ``gh`` and read what it asked
gh to do.

THE FAKE GH ANSWERS ONLY WHAT IT IS ASKED. ``gh pr view --json a,b`` returns
fields a and b and nothing else, as the real one does. A stub that returned the
whole record would have hidden what these found: the command asked for
``headRefName,title,isDraft`` and later tried to keep the body it never asked
for, so "KEEP WHAT THE AUTHOR WROTE" (2026-09-21) had never worked and every
stamp replaced the author's description with the three-line block.
"""

from __future__ import annotations

import json
import subprocess
from types import SimpleNamespace

import click
import pytest
from click.testing import CliRunner

from divineos.cli import stamp_ready_command as src

TREE = "ab" * 20
AUTHOR_WORDS = "Why this exists: the old routine rewrote every commit for nothing."


class FakeGh:
    def __init__(self, record: dict) -> None:
        self.record = record
        self.calls: list[list[str]] = []

    def run(self, args, **kwargs):
        args = list(args)
        self.calls.append(args)
        if args[:3] == ["gh", "pr", "view"]:
            wanted = args[args.index("--json") + 1].split(",")
            answer = {k: self.record[k] for k in wanted if k in self.record}
            return subprocess.CompletedProcess(args, 0, json.dumps(answer), "")
        if args[:3] in (["gh", "pr", "edit"], ["gh", "pr", "ready"]):
            return subprocess.CompletedProcess(args, 0, "", "")
        raise AssertionError(f"the stamp command ran something it should not: {args}")

    def body_written(self) -> str | None:
        for call in self.calls:
            if call[:3] == ["gh", "pr", "edit"]:
                return call[call.index("--body") + 1]
        return None


@pytest.fixture
def stamped(monkeypatch):
    gh = FakeGh(
        {
            "headRefName": "some/branch",
            "title": "Retire the routine",
            "isDraft": True,
            "body": AUTHOR_WORDS,
            "headRefOid": "c" * 40,
        }
    )
    monkeypatch.setattr(src.subprocess, "run", gh.run)
    from divineos.cli import audit_sync_command
    from divineos.core.watchmen import merge_stamp, shared_sync

    monkeypatch.setattr(shared_sync, "sync_from_shared", lambda: None)
    monkeypatch.setattr(audit_sync_command, "render_sync_report", lambda _r: None)
    monkeypatch.setattr(merge_stamp, "pr_head_tree_hash", lambda _n: TREE)
    monkeypatch.setattr(
        merge_stamp,
        "validate_round",
        lambda *_a, **_k: SimpleNamespace(ok=True, age_days=1.0, reason="", remedy=""),
    )
    monkeypatch.setattr(src, "_confirmed_trees", lambda _round: {TREE})

    group = click.Group()
    src.register(group)
    result = CliRunner().invoke(
        group,
        [
            "stamp-ready",
            "7",
            "--audit-round",
            "round-abc",
            "--despite-stations",
            "stubbed board for a unit test",
            "--no-auto-merge",
        ],
    )
    return gh, result


def test_the_run_finishes(stamped) -> None:
    _gh, result = stamped
    assert result.exit_code == 0, result.output


def test_the_trailer_and_tree_are_written_into_the_body(stamped) -> None:
    gh, _result = stamped
    body = gh.body_written()
    assert body is not None, "the command never asked gh to edit the body"
    assert "External-Review: round-abc" in body
    assert TREE in body


def test_the_draft_is_cleared_only_after_the_body_is_written(stamped) -> None:
    gh, _result = stamped
    kinds = [c[2] for c in gh.calls if c[:2] == ["gh", "pr"] and c[2] in ("edit", "ready")]
    assert kinds == ["edit", "ready"]


def test_the_authors_own_words_survive_stamping(stamped) -> None:
    gh, _result = stamped
    body = gh.body_written() or ""
    assert AUTHOR_WORDS in body, "the stamp replaced what the author wrote"
    # And the trailer is still the LAST thing, where the server-side check looks.
    assert body.rstrip().splitlines()[-1].startswith("External-Review:")


def test_nothing_in_the_run_touches_the_branchs_history(stamped) -> None:
    # By the command asked for, never by words anywhere in an argument: the body
    # carries the author's prose, which may say "commit" or "rewrite" legitimately.
    gh, _result = stamped
    allowed = {("gh", "pr", "view"), ("gh", "pr", "edit"), ("gh", "pr", "ready")}
    assert gh.calls, "the fake saw no calls at all, so this proves nothing"
    assert {tuple(c[:3]) for c in gh.calls} <= allowed
    assert not any(c[0] == "git" for c in gh.calls)
