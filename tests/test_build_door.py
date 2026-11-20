"""The three build voices as one door (core/build_door.py).

Pins what the walks asked for (walk-ac107ce5697d, walk-e6d7ea81fee7): one refusal that names everything owed, each voice
keeping its own text and its own failure rule, a voice that cannot run saying so loudly, the bypass marker spent last,
the remedy list exempting the verify voice only, and the payload never travelling as a command-line argument.
"""

from __future__ import annotations

import json
import shutil
import sys

import pytest

from divineos.core import build_door as bd


def _payload(tool: str = "Write", **tool_input: object) -> str:
    return json.dumps({"tool_name": tool, "tool_input": tool_input})


def test_one_refusal_prints_that_voices_own_text_exactly() -> None:
    assert bd.render([("verify", "ONLY THIS")]) == "ONLY THIS"


def test_two_refusals_get_one_header_and_both_texts() -> None:
    out = bd.render([("reach", "REACH TEXT"), ("work-item", "ITEM TEXT")])
    assert out.startswith("BUILD DOOR -- 2 things are owed")
    assert "REACH TEXT" in out and "ITEM TEXT" in out
    assert out.count("BUILD DOOR") == 1


def test_reach_voice_ignores_a_call_that_is_not_a_store_write() -> None:
    assert bd.reach_voice("Write", {"file_path": "src/divineos/core/x.py"}) is None
    assert bd.reach_voice("Bash", {"command": "git status"}) is None


def test_reach_remedy_is_exempt() -> None:
    assert bd.reach_voice("Bash", {"command": 'divineos reach open "x"'}) is None


def test_reach_voice_asks_after_a_store_write(monkeypatch: pytest.MonkeyPatch) -> None:
    from divineos.core import reach_check

    call = {"command": 'divineos learn "something"'}
    monkeypatch.setattr(reach_check, "gate_status", lambda: (True, "OPEN CHECK MESSAGE"))
    assert bd.reach_voice("Bash", call) == "OPEN CHECK MESSAGE"
    monkeypatch.setattr(reach_check, "gate_status", lambda: (False, ""))
    monkeypatch.setattr(reach_check, "satisfied_recently", lambda: (True, "done"))
    assert bd.reach_voice("Bash", call) is None
    monkeypatch.setattr(reach_check, "satisfied_recently", lambda: (False, "never asked"))
    assert bd.reach_voice("Bash", call) == bd.REACH_REFUSAL


def test_a_voice_that_cannot_import_says_so_and_stands_aside(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setitem(sys.modules, "divineos.core.verify_before_build_signal", None)
    assert bd.verify_voice("Write", {"file_path": "x.py"}) is None
    assert "NOT RUNNING" in capsys.readouterr().err


def test_a_crashing_voice_does_not_take_the_others_down(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from divineos.core import work_item_doorman

    def boom(_raw: str) -> None:
        raise RuntimeError("store unreadable")

    monkeypatch.setattr(work_item_doorman, "gate_from_stdin", boom)
    assert bd.work_item_voice("{}") is None
    assert "check raised" in capsys.readouterr().err
    monkeypatch.setattr(bd, "reach_voice", lambda *_: "R")
    monkeypatch.setattr(bd, "verify_voice", lambda *_: None)
    assert bd.owed(_payload(file_path="x.py")) == [("reach", "R")]


def _voices(monkeypatch: pytest.MonkeyPatch, *, reach=None, verify=None, item=None, remedy=False):
    monkeypatch.setattr(bd, "reach_voice", lambda *_: reach)
    monkeypatch.setattr(bd, "verify_voice", lambda *_: verify)
    monkeypatch.setattr(bd, "work_item_voice", lambda *_: item)
    monkeypatch.setattr(bd, "_is_remedy", lambda _raw: remedy)
    spent: list[int] = []
    monkeypatch.setattr(bd, "_spend_verify_bypass", lambda *_: spent.append(1) or True)
    return spent


def test_a_refusal_for_another_voice_never_burns_the_bypass(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    spent = _voices(monkeypatch, verify="V", item="W")
    out = bd.owed(_payload(file_path="x.py"))
    assert [v for v, _ in out] == ["verify", "work-item"]
    assert spent == []


def test_the_bypass_is_spent_when_verify_is_the_only_thing_in_the_way(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    spent = _voices(monkeypatch, verify="V")
    assert bd.owed(_payload(file_path="x.py")) == []
    assert spent == [1]


def test_the_remedy_list_exempts_verify_only(monkeypatch: pytest.MonkeyPatch) -> None:
    _voices(monkeypatch, reach="R", verify="V", item="W", remedy=True)
    out = bd.owed(_payload("Bash", command='divineos learn "x"'))
    assert [v for v, _ in out] == ["reach", "work-item"]


def test_the_remedy_check_takes_a_huge_payload_on_stdin_not_as_an_argument() -> None:
    if shutil.which("bash") is None or not bd.REMEDY_LIB.is_file():
        pytest.skip("bash or the remedy list is not here")
    big = _payload(content="x" * 400_000, file_path="a.py")
    assert bd._is_remedy(big) is False


def test_the_real_remedy_list_is_asked_through_gits_bash_and_answers_both_ways() -> None:
    """Found by running it: a bare `bash` on Windows resolved to the Linux-subsystem one, the list never loaded, and a
    genuine remedy read as not-a-remedy without a word."""
    if bd._bash() is None or not bd.REMEDY_LIB.is_file():
        pytest.skip("bash or the remedy list is not here")
    assert bd._is_remedy(_payload("Bash", command='divineos goal add "a goal"')) is True
    assert bd._is_remedy(_payload("Bash", command="git status")) is False


@pytest.mark.parametrize(
    "command",
    [
        'divineos learn "x" && sed -i s/a/b/ somefile.py',
        'divineos learn "x"; python edit_something.py',
        'divineos learn "x" | tee some_file.py',
    ],
)
def test_a_chained_command_does_not_ride_a_remedy_exemption(command: str) -> None:
    """Aria 2026-11-20: the exemptions that stay first are the splitters. A real action chained behind a remedy must
    not be waved through (the list requires EVERY acting segment to be a remedy)."""
    if bd._bash() is None or not bd.REMEDY_LIB.is_file():
        pytest.skip("bash or the remedy list is not here")
    assert bd._is_remedy(_payload("Bash", command=command)) is False


@pytest.mark.parametrize("broken", ["reach", "verify", "work-item"])
def test_breaking_any_one_core_leaves_the_other_two_answering(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], broken: str
) -> None:
    """One process must not mean one crash silences three voices (Aria, walk-ac107ce5697d Schneier)."""
    from divineos.core import reach_check, verify_before_build_signal, work_item_doorman

    def boom(*_a: object, **_k: object) -> None:
        raise RuntimeError("core broken on purpose")

    stand = {
        "reach": ("reach_voice", lambda *_: "R"),
        "verify": ("verify_voice", lambda *_: "V"),
        "work-item": ("work_item_voice", lambda *_: "W"),
    }
    for voice, (name, fn) in stand.items():
        if voice != broken:
            monkeypatch.setattr(bd, name, fn)
    monkeypatch.setattr(bd, "_is_remedy", lambda _raw: False)
    if broken == "reach":
        monkeypatch.setattr(reach_check, "gate_status", boom)
        call = _payload("Bash", command='divineos learn "x"')
    elif broken == "verify":
        monkeypatch.setattr(verify_before_build_signal, "check_should_block", boom)
        call = _payload(file_path="x.py")
    else:
        monkeypatch.setattr(work_item_doorman, "gate_from_stdin", boom)
        call = _payload(file_path="x.py")
    voices = [v for v, _ in bd.owed(call)]
    assert broken not in voices
    assert set(voices) == {"reach", "verify", "work-item"} - {broken}
    assert capsys.readouterr().err, "the voice that could not run must say so, never pass quietly"


def test_a_bypass_is_one_shot(monkeypatch: pytest.MonkeyPatch) -> None:
    """Kept for the sole-refusal case only, and a second identical call is refused again (Aria: kept, not carried)."""
    answers = iter([True, False])
    _voices(monkeypatch, verify="V")
    monkeypatch.setattr(bd, "_spend_verify_bypass", lambda *_: next(answers))
    call = _payload(file_path="x.py")
    assert bd.owed(call) == []
    assert [v for v, _ in bd.owed(call)] == ["verify"]


def test_unparseable_input_opens_the_door() -> None:
    assert bd.owed("not json") == []
    assert bd.owed("[1, 2]") == []
