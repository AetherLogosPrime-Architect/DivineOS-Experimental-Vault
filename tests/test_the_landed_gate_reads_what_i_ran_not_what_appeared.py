"""The landed-claim gate decides what I DID from the commands I ran, not from text that appeared (2026-12-14).

Dad, 4:31 PM: the gate held four honest replies in a day that said work was NOT pushed, and "either you will fucking
fix it or you will not". Measured on the real transcript before any code: the gate found 29 push matches in a
stretch where I ran no push, and every one printed came from text I READ (the gate's own source file and an old
draft, which quote "git -C <folder> push" in their comments). The stream the gate judges is the raw transcript: his
words, mine, every file read, every tool's output. So "did I push" meant "did push-sounding text appear". It also
failed the other way: a file I wrote that mentions `git ls-remote` counted as a read of the remote.

These build real-shaped transcripts (assistant `tool_use` blocks with commands, user `tool_result` blocks) and go
through the real surface, which no test did before. A pair is the point: the old route (judging the raw stream)
must fail each case this fix cures, or the test proves nothing.
"""

from __future__ import annotations

import json

import pytest

from divineos.core import hook_surfaces as hs
from divineos.core.landed_claim import assess

DENIAL = "Nothing is on GitHub; the save is local only."
CLAIM = "The branch landed on the remote."


def _typed(text: str) -> str:
    return json.dumps({"type": "user", "message": {"role": "user", "content": text}})


def _say(text: str) -> str:
    return json.dumps(
        {
            "type": "assistant",
            "message": {"role": "assistant", "content": [{"type": "text", "text": text}]},
        }
    )


def _call(tool: str, field: str, value: str, tid: str | None = "t1") -> str:
    block: dict = {"type": "tool_use", "name": tool, "input": {field: value}}
    if tid is not None:
        block["id"] = tid
    return json.dumps({"type": "assistant", "message": {"role": "assistant", "content": [block]}})


def _bash(command: str, tid: str | None = "t1") -> str:
    return _call("Bash", "command", command, tid)


def _result(text: str, tid: str | None = "t1") -> str:
    block: dict = {"type": "tool_result", "content": text}
    if tid is not None:
        block["tool_use_id"] = tid
    return json.dumps({"type": "user", "message": {"role": "user", "content": [block]}})


def _write(tmp_path, lines: list[str]):
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def _ran(tmp_path, lines: list[str]) -> str:
    from divineos.core.landed_claim import what_i_ran

    path = _write(tmp_path, lines)
    return what_i_ran(hs._this_turns_action_stream({"transcript_path": str(path)}))


def _raw(tmp_path, lines: list[str]) -> str:
    path = _write(tmp_path, lines)
    return hs._this_turns_action_stream({"transcript_path": str(path)})


QUOTES_A_PUSH = "# Any git command line with the word push, so git -C <folder> push counts too"


class TestTheExactFailureHeMet:
    def test_a_file_i_read_that_quotes_a_push_is_not_a_push(self, tmp_path) -> None:
        lines = [
            _typed("how is it"),
            _call("Read", "file_path", "src/divineos/core/landed_claim.py", "r1"),
            _result(QUOTES_A_PUSH, "r1"),
            _say(DENIAL),
        ]
        # control: the OLD route (the raw stream) is fooled, or this test proves nothing
        assert assess(DENIAL, _raw(tmp_path, lines)).refuses is True
        assert assess(DENIAL, _ran(tmp_path, lines)).refuses is False

    def test_the_real_surface_lets_the_denial_through(self, tmp_path) -> None:
        path = _write(
            tmp_path,
            [
                _typed("how is it"),
                _call("Read", "file_path", "x.py", "r1"),
                _result(QUOTES_A_PUSH, "r1"),
                _say(DENIAL),
            ],
        )
        out = hs.landed_claim_surface({"transcript_path": str(path)})
        assert out is not None and out.refused is False


class TestAFileIWroteIsNotARead:
    def test_writing_a_draft_that_mentions_ls_remote_does_not_read_the_remote(
        self, tmp_path
    ) -> None:
        lines = [
            _typed("did it go"),
            _bash("git push origin b", "p1"),
            _result("", "p1"),
            _call("Write", "content", "to check: git ls-remote origin b", "w1"),
            _result("ok", "w1"),
            _say(CLAIM),
        ]
        assert assess(CLAIM, _raw(tmp_path, lines)).refuses is False  # old route: falsely cleared
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True

    def test_the_real_surface_still_holds_that_claim(self, tmp_path) -> None:
        path = _write(
            tmp_path,
            [
                _typed("did it go"),
                _bash("git push origin b", "p1"),
                _result("", "p1"),
                _call("Write", "content", "git ls-remote origin b", "w1"),
                _result("ok", "w1"),
                _say(CLAIM),
            ],
        )
        out = hs.landed_claim_surface({"transcript_path": str(path)})
        assert out is not None and out.refused is True


class TestARealPushStillEngagesTheGate:
    def test_a_real_push_and_no_read_holds_an_arrival_claim(self, tmp_path) -> None:
        lines = [_typed("go"), _bash("git push origin b", "p1"), _result("", "p1"), _say(CLAIM)]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True

    def test_a_push_then_a_real_read_of_the_remote_clears_it(self, tmp_path) -> None:
        lines = [
            _typed("go"),
            _bash("git push origin b", "p1"),
            _result("", "p1"),
            _bash("git ls-remote origin b", "r1"),
            _result("abc\trefs/heads/b", "r1"),
            _say(CLAIM),
        ]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is False

    def test_a_push_whose_own_output_printed_the_reference_counts_as_the_destination_answering(
        self, tmp_path
    ) -> None:
        lines = [
            _typed("go"),
            _bash("git push origin b", "p1"),
            _result("   abc1234..def5678  b -> b", "p1"),
            _say(CLAIM),
        ]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is False

    def test_a_push_still_running_has_no_output_so_the_claim_is_held(self, tmp_path) -> None:
        lines = [_typed("go"), _bash("git push origin b", "p1"), _say(CLAIM)]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True

    def test_a_read_made_before_the_last_push_does_not_speak_for_it(self, tmp_path) -> None:
        lines = [
            _typed("go"),
            _bash("git ls-remote origin b", "r1"),
            _result("abc\trefs/heads/b", "r1"),
            _bash("git push origin b", "p1"),
            _result("", "p1"),
            _say(CLAIM),
        ]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True


@pytest.mark.parametrize(
    "command",
    [
        "git push origin b",
        'git -C "C:/some folder" push origin b',
        "git -c core.x=1 push origin b",
        "cd work && git push origin b",
        "PYTHONPATH=x git push origin b",
        "git add -A\ngit commit -m msg\ngit push origin b",
        "bash scripts/divineos_push.sh origin b",
        "gh pr create --title t --body b",
        "gh pr ready 12",
    ],
)
def test_every_real_form_of_a_push_counts(tmp_path, command: str) -> None:
    lines = [_typed("go"), _bash(command, "p1"), _result("", "p1"), _say(CLAIM)]
    assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True


@pytest.mark.parametrize(
    "command",
    [
        'divineos reflection-note "the fix was to git push it"',
        'git commit -m "nothing here will git push anything"',
        "echo 'git push origin b'",
        "git status",
        "git log --oneline -3",
    ],
)
def test_a_command_that_only_mentions_or_is_not_a_push_is_not_one(tmp_path, command: str) -> None:
    from divineos.core.landed_claim import what_i_ran

    lines = [_typed("go"), _bash(command, "p1"), _result("", "p1"), _say(DENIAL)]
    stream = what_i_ran(_raw(tmp_path, lines))
    assert "push" not in stream, stream
    assert assess(DENIAL, stream).refuses is False


@pytest.mark.parametrize(
    "command",
    [
        "git ls-remote origin b",
        "git fetch origin",
        "git show origin/main",
        "git log --oneline origin/main",
        "git rev-parse origin/main",
        "python scripts/verify_push_landed.py --branch b",
    ],
)
def test_every_real_form_of_reading_the_remote_counts(tmp_path, command: str) -> None:
    lines = [
        _typed("go"),
        _bash("git push origin b", "p1"),
        _result("", "p1"),
        _bash(command, "r1"),
        _result("ok", "r1"),
        _say(CLAIM),
    ]
    assert assess(CLAIM, _ran(tmp_path, lines)).refuses is False


class TestFailingTowardCounting:
    def test_a_command_i_cannot_parse_is_counted_not_dropped(self, tmp_path) -> None:
        # an unmatched quote: a hidden push must never be lost to a parse failure
        lines = [_typed("go"), _bash("echo 'oops; git push origin b", "p1"), _say(CLAIM)]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True

    def test_powershell_commands_count_too(self, tmp_path) -> None:
        lines = [
            _typed("go"),
            _call("PowerShell", "command", "git push origin b", "p1"),
            _result("", "p1"),
            _say(CLAIM),
        ]
        assert assess(CLAIM, _ran(tmp_path, lines)).refuses is True

    def test_results_pair_to_calls_by_id_and_fall_back_to_order_without_one(self, tmp_path) -> None:
        by_id = [
            _typed("go"),
            _bash("git push origin b", "p1"),
            _result("   abc1234..def5678  b -> b", "p1"),
            _say(CLAIM),
        ]
        no_id = [
            _typed("go"),
            _bash("git push origin b", None),
            _result("   abc1234..def5678  b -> b", None),
            _say(CLAIM),
        ]
        assert assess(CLAIM, _ran(tmp_path, by_id)).refuses is False
        assert assess(CLAIM, _ran(tmp_path, no_id)).refuses is False


def test_a_stream_that_cannot_be_read_is_could_not_run_and_never_a_quiet_turn(
    tmp_path, monkeypatch
) -> None:
    path = _write(tmp_path, [_typed("go"), _say(CLAIM)])

    def cannot_read(_payload: dict) -> str:
        raise OSError("fixture: the transcript cannot be read")

    monkeypatch.setattr(hs, "_this_turns_action_stream", cannot_read)
    out = hs.landed_claim_surface({"transcript_path": str(path)})
    assert out is not None and out.state == "could-not-run" and out.refused is False
