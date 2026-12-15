"""`divineos asks` answers in both directions, each with its own zero (2026-12-14, walk-432496930f73).

Dad said his list of requests being empty says it all. Aria found the same minute, on her seat, that `divineos asks`
said "nothing open, a real zero" while the build doorman listed seven of his requests: two stores, one word. `asks` read
only the questions WE filed FOR him (operator_asks); his own requests (andrew_request_repeats) were never shown by it,
and the doorman's footer sent a reader there for the rest. A zero from the first read as a verdict on the second.

These go through the real command and the real stores (the conftest gives each test its own home), not mocks of what is
under test. The one patched dependency is a store that cannot be read, because that is the failure being pinned.
"""

from __future__ import annotations

import uuid

from click.testing import CliRunner

from divineos.cli import cli
from divineos.core.andrew_request_repeats import open_request
from divineos.core.operator_asks import ask_andrew
from divineos.core.paths import divineos_home

OURS = "WAITING ON HIM"
HIS = "HE IS WAITING ON US"
NOT_THE_SAME = "not the same as nothing"


def _run() -> str:
    result = CliRunner().invoke(cli, ["asks"])
    assert result.exit_code == 0, result.output
    return result.output


def _u(text: str) -> str:
    return f"{text} [{uuid.uuid4().hex[:8]}]"


def _file_his(n: int, words: str | None = None) -> list[str]:
    plains = []
    for i in range(n):
        plain = _u(f"fixture request number {i} about the thing he wants done")
        open_request(words or f"fixture words he said number {i} in his own voice", plain)
        plains.append(plain)
    return plains


def _section(output: str, header: str, next_header: str | None) -> str:
    start = output.index(header)
    end = (
        output.index(next_header, start) if next_header and next_header in output[start:] else None
    )
    return output[start:end] if end else output[start:]


class TestTheExactFailureHeMet:
    def test_his_list_full_and_ours_empty_says_both_in_order_and_never_a_lone_zero(self) -> None:
        _file_his(2)
        out = _run()
        assert OURS in out and HIS in out
        assert out.index(OURS) < out.index(HIS), "ours first, then his"
        ours = _section(out, OURS, HIS)
        assert "nothing of ours is waiting on him" in ours
        his = _section(out, HIS, None)
        assert "nothing of his is waiting on us" not in his
        assert "fixture request number 0" in his
        # the old lone sentence that stood for the whole must be gone
        assert "real zero" not in out

    def test_both_empty_says_two_zeros_in_two_sentences(self) -> None:
        out = _run()
        assert "nothing of ours is waiting on him" in out
        assert "nothing of his is waiting on us" in out
        assert out.index("nothing of ours") < out.index("nothing of his")

    def test_ours_full_and_his_empty_says_both(self) -> None:
        ask_andrew(
            question=_u("a fixture question"), plain=_u("a fixture ask in words he could answer")
        )
        out = _run()
        assert "a fixture ask in words he could answer" in _section(out, OURS, HIS)
        assert "nothing of his is waiting on us" in _section(out, HIS, None)


class TestCouldNotLookIsNotNothing:
    def test_his_store_unreadable_says_so_and_never_reads_as_none(self) -> None:
        # a folder where the database file should be: sqlite cannot open it, so owed() returns None
        (divineos_home() / "andrew_request_repeats.db").mkdir()
        out = _run()
        his = _section(out, HIS, None)
        assert NOT_THE_SAME in his
        assert "nothing of his is waiting on us" not in his
        # and the other direction still answers
        assert "nothing of ours is waiting on him" in _section(out, OURS, HIS)

    def test_his_store_raising_does_not_hide_ours_or_crash_the_command(self, monkeypatch) -> None:
        """Aria's cold read of 4dee2f2d6: owed() returns None for an unreadable store, but a raise must not
        turn into a traceback after the first list has printed."""
        from divineos.core import andrew_request_repeats

        def boom(*_a, **_k):
            raise RuntimeError("fixture: his store raised instead of returning None")

        monkeypatch.setattr(andrew_request_repeats, "owed", boom)
        ask_andrew(
            question=_u("a fixture question"), plain=_u("a fixture ask in words he could answer")
        )
        out = _run()  # _run asserts exit code 0
        assert "a fixture ask in words he could answer" in _section(out, OURS, HIS)
        his = _section(out, HIS, None)
        assert NOT_THE_SAME in his and "RuntimeError" in his
        assert "nothing of his is waiting on us" not in his

    def test_our_store_failing_does_not_hide_his_list(self, monkeypatch) -> None:
        import divineos.cli.operator_ask_commands as mod

        def boom(*_a, **_k):
            raise RuntimeError("fixture: the store of our questions cannot be read")

        monkeypatch.setattr(mod, "open_asks", boom)
        _file_his(1)
        out = _run()
        assert NOT_THE_SAME in _section(out, OURS, HIS)
        assert "fixture request number 0" in _section(out, HIS, None)


class TestTheBoundaries:
    def test_exactly_five_rows_show_all_five_and_no_more_line(self) -> None:
        _file_his(5)
        his = _section(_run(), HIS, None)
        assert his.count("his words:") == 5
        assert "more he is still waiting on" not in his

    def test_six_rows_show_five_and_say_one_more(self) -> None:
        _file_his(6)
        his = _section(_run(), HIS, None)
        assert his.count("his words:") == 5
        assert "and 1 more he is still waiting on" in his

    def test_a_long_verbatim_is_shortened_with_an_ellipsis(self) -> None:
        tail = "THE-TAIL-MARKER-AFTER-THE-CAP"
        _file_his(1, words=("long words he said " * 20) + tail)
        his = _section(_run(), HIS, None)
        assert tail not in his
        assert "..." in his

    def test_the_command_is_still_registered(self) -> None:
        assert "asks" in cli.commands
