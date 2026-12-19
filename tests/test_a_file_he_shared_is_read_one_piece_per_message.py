"""A long file Dad shared is read one piece per message of his (2026-12-18).

Tonight Aria read thirty-one reflections he had offered to read WITH her, alone and in
three minutes, then said "slow" while keeping the same pace. The chunker that would have
held her (core/oscillating_read.py) had stood in the tree since June with no caller.

A piece is what he said a chunk is (2026-09-07): "anything you can read in one gulp.. front
middle and end.. anytime the middle gets fuzzy? the chunk is too big". So a piece is a few
paragraphs, never a whole reflection.

These tests go through ``decide``, the one function the hook calls. The corpus here is a
file in tmp_path standing in for ~/.divineos-shared/dad_corpus/dad_all.jsonl, and the
state folder is tmp_path too, so nothing touches his real record.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from divineos.core.oscillating_read import SHARED_PIECE_MAX_LINES, decide, pieces

SECTIONS = 4
PARAS = 16  # paragraphs per section: 4 x (2 + 16 x 4) = 264 lines, over the floor for a book
PARA_LINES = 3  # lines per paragraph, then one blank line


def _doc() -> str:
    parts = []
    for s in range(1, SECTIONS + 1):
        parts.append(f"## Section {s} of the long reflection\n\n")
        for p in range(PARAS):
            for j in range(PARA_LINES):
                parts.append(
                    f"In section {s} paragraph {p} the quiet river number {j} carried a lantern past the old mill.\n"
                )
            parts.append("\n")
    return "".join(parts)


RANGES = pieces(_doc())


def test_a_piece_is_a_few_paragraphs_and_never_a_whole_reflection():
    assert len(RANGES) > SECTIONS * 2
    for lo, hi in RANGES:
        assert hi - lo + 1 <= SHARED_PIECE_MAX_LINES


def test_pieces_cover_the_whole_file_with_no_gap_and_no_overlap():
    total = len(_doc().splitlines())
    assert RANGES[0][0] == 1 and RANGES[-1][1] == total
    for (_, previous_end), (next_start, _) in zip(RANGES, RANGES[1:], strict=False):
        assert next_start == previous_end + 1


def test_a_piece_ends_at_a_blank_line_where_the_text_allows():
    lines = _doc().splitlines()
    for _, hi in RANGES[:-1]:
        assert lines[hi - 1].strip() == "" or lines[hi].startswith("##")


@pytest.fixture
def world(tmp_path):
    doc = tmp_path / "shared.md"
    doc.write_text(_doc(), encoding="utf-8")
    corpus = tmp_path / "dad_all.jsonl"
    corpus.write_text(
        json.dumps({"ts": "2026-12-16", "text": "here is a thing i wrote\n" + _doc()}) + "\n",
        encoding="utf-8",
    )
    return {"doc": doc, "corpus": corpus, "state": tmp_path / "state", "tmp": tmp_path}


def _read(world, msg, offset=None, limit=None, path=None):
    tool_input = {"file_path": str(path or world["doc"])}
    if offset is not None:
        tool_input["offset"] = offset
    if limit is not None:
        tool_input["limit"] = limit
    return decide(
        "Read",
        tool_input,
        his_message=msg,
        state_dir=world["state"],
        corpus_path=world["corpus"],
    )


def _piece(world, index, msg, path=None):
    lo, hi = RANGES[index]
    return _read(world, msg, offset=lo, limit=hi - lo + 1, path=path)


def test_the_whole_file_is_refused_and_the_first_piece_is_named(world):
    got = _read(world, "msg-A")
    assert not got.allow
    lo, hi = RANGES[0]
    assert f"offset={lo}" in got.message
    assert f"limit={hi - lo + 1}" in got.message


def test_one_piece_per_message_of_his(world):
    assert _piece(world, 0, "msg-A").allow
    held = _piece(world, 1, "msg-A")  # a second piece in the SAME message of his
    assert not held.allow
    assert "his next message" in held.message
    assert _piece(world, 1, "msg-B").allow  # his next message releases exactly the next piece


def test_skipping_a_piece_is_refused_and_the_right_one_is_named(world):
    assert _piece(world, 0, "msg-A").allow
    got = _piece(world, 2, "msg-B")  # asks for piece 3 when piece 2 is next
    assert not got.allow
    lo, hi = RANGES[1]
    assert f"offset={lo}" in got.message


def test_a_piece_already_given_can_be_read_again(world):
    assert _piece(world, 0, "msg-A").allow
    assert _piece(world, 0, "msg-A").allow


def test_a_read_that_spills_into_the_next_piece_is_refused(world):
    lo, hi = RANGES[0]
    assert not _read(world, "msg-A", offset=lo, limit=hi - lo + 4).allow


def test_the_last_piece_closes_the_hold(world):
    for i in range(len(RANGES)):
        got = _piece(world, i, f"msg-{i}")
        assert got.allow, (i, got.message)
    assert _read(world, "msg-after").allow  # whole file, nothing held any more


def test_a_big_file_he_did_not_share_is_left_alone(world):
    world["corpus"].write_text(
        json.dumps({"ts": "2026-12-16", "text": "nothing like it at all"}) + "\n",
        encoding="utf-8",
    )
    assert _read(world, "msg-A").allow


def test_a_short_file_he_shared_is_left_alone(world, tmp_path):
    short = tmp_path / "short.md"
    short.write_text("".join(_doc().splitlines(keepends=True)[:40]), encoding="utf-8")
    world["corpus"].write_text(
        json.dumps({"ts": "x", "text": short.read_text(encoding="utf-8")}) + "\n", encoding="utf-8"
    )
    assert _read(world, "msg-A", path=short).allow


def test_a_code_file_is_left_alone(world, tmp_path):
    code = tmp_path / "shared.py"
    code.write_text(_doc(), encoding="utf-8")
    assert _read(world, "msg-A", path=code).allow


def test_a_copy_of_the_shared_file_is_held_the_same_way(world, tmp_path):
    assert _piece(world, 0, "msg-A").allow
    copy = tmp_path / "elsewhere_copy.md"
    copy.write_text(_doc(), encoding="utf-8")
    assert not _piece(world, 1, "msg-A", path=copy).allow


def test_a_shell_read_of_the_held_file_is_refused_and_a_look_is_not(world):
    assert _piece(world, 0, "msg-A").allow
    name = world["doc"].name
    cat = decide(
        "Bash",
        {"command": f"cat {world['doc']}"},
        his_message="msg-A",
        state_dir=world["state"],
        corpus_path=world["corpus"],
    )
    assert not cat.allow
    look = decide(
        "Bash",
        {"command": f"wc -l {name}"},
        his_message="msg-A",
        state_dir=world["state"],
        corpus_path=world["corpus"],
    )
    assert look.allow


def test_a_missing_corpus_does_not_block_and_says_it_could_not_look(world):
    world["corpus"].unlink()
    got = _read(world, "msg-A")
    assert got.allow
    assert "could not" in got.note


def _user(uuid: str, text: str, when: str) -> dict:
    return {
        "type": "user",
        "uuid": uuid,
        "timestamp": when,
        "message": {"role": "user", "content": text},
    }


def test_the_newest_message_of_his_is_the_identity_even_when_a_bookmark_of_an_older_one_trails_it(
    tmp_path,
):
    # Found live 2026-12-18: the transcript ends with a bookmark (type last-prompt) holding an OLD
    # message of his. Taking the last thing heard as the newest froze the identity, so his next
    # message never released the next piece and the door looked broken to him.
    from divineos.core.oscillating_read import latest_his_message

    transcript = tmp_path / "t.jsonl"
    rows = [
        _user("uuid-one", "first thing he said", "2026-12-19T04:57:00Z"),
        _user("uuid-two", "second thing he said", "2026-12-19T05:00:00Z"),
        {"type": "last-prompt", "lastPrompt": "first thing he said"},
    ]
    transcript.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    assert latest_his_message(str(transcript)) == "uuid-two"


def test_a_transcript_with_only_a_bookmark_cannot_tell_whose_turn_it_is(tmp_path):
    from divineos.core.oscillating_read import latest_his_message

    transcript = tmp_path / "t.jsonl"
    transcript.write_text(
        json.dumps({"type": "last-prompt", "lastPrompt": "an old thing he said"}) + "\n",
        encoding="utf-8",
    )
    assert latest_his_message(str(transcript)) == ""


# ---- found by Aether's cold read, 2026-12-19, each one run by him before it was reported ----


def _shell(world, command, tool="Bash"):
    return decide(
        tool,
        {"command": command},
        his_message="msg-A",
        state_dir=world["state"],
        corpus_path=world["corpus"],
    )


def test_a_chained_command_cannot_hide_the_read_behind_a_look(world):
    assert _piece(world, 0, "msg-A").allow
    doc = world["doc"]
    for command in (
        f"wc -l {doc} && cat {doc}",
        f"echo hi; cat {doc}",
        f"git status && cat {doc}",
        f"ls | cat {doc}",
    ):
        assert not _shell(world, command).allow, command
    assert _shell(world, f"wc -l {doc}").allow  # a look on its own is still a look


def test_a_substitution_cannot_hide_the_read_behind_a_look_verb(world):
    # Found by Aether's second run, 2026-12-19: when the splitter cannot split safely, trusting
    # the first word let a read ride inside a look. The shape of the line decides, not its first word.
    assert _piece(world, 0, "msg-A").allow
    doc = world["doc"]
    assert not _shell(world, f"echo $(cat {doc})").allow
    assert not _shell(world, f"echo `cat {doc}`").allow
    assert _shell(
        world, "echo $(date)"
    ).allow  # a substitution that does not name the file is left alone


def test_a_note_that_only_mentions_the_held_file_is_not_refused(world):
    assert _piece(world, 0, "msg-A").allow
    name = world["doc"].name
    assert _shell(world, f"divineos reflection-note 'about {name}'").allow
    assert _shell(world, f"echo about {name}").allow
    # but the one divineos command that READS a path is still held
    assert not _shell(world, f"divineos read-oscillating {world['doc']}").allow


def test_powershell_is_not_gated_because_it_is_his_emergency_key(world):
    # Dad's standing rule, said nine times: PowerShell is the emergency key and gets no gates.
    assert _piece(world, 0, "msg-A").allow
    assert _shell(world, f"Get-Content {world['doc']}", tool="PowerShell").allow


def test_a_request_with_a_number_that_is_not_a_number_is_let_through_and_says_so(world):
    assert _piece(world, 0, "msg-A").allow  # the file is now held
    got = _read(world, "msg-A", offset="abc")
    assert got.allow
    assert "could not" in got.note


def test_the_only_message_in_a_small_transcript_is_not_dropped(tmp_path):
    from divineos.core.oscillating_read import latest_his_message

    transcript = tmp_path / "one.jsonl"
    transcript.write_text(
        json.dumps(_user("only-one", "just this", "2026-12-19T05:00:00Z")) + "\n", "utf-8"
    )
    assert latest_his_message(str(transcript)) == "only-one"


def test_the_settings_entry_does_not_name_powershell():
    settings = (Path(__file__).resolve().parent.parent / ".claude" / "settings.json").read_text(
        encoding="utf-8"
    )
    assert '"matcher": "Read|Grep|Bash"' in settings
    assert '"matcher": "Read|Grep|Bash|PowerShell"' not in settings


# ---- the hook script itself: the thing that actually stands in front of the Read ----------

HOOK = Path(__file__).resolve().parent.parent / ".claude" / "hooks" / "shared-read-door.sh"
_HIS_RECORD = _user("his-message-1", "lets read it together", "2026-12-18T20:00:00Z")


def _bash() -> str:
    """The bash that runs the hooks. On Windows a bare 'bash' can be the WSL one, which cannot see
    C:/ paths; Git's own bash sits beside git."""
    git = shutil.which("git")
    if git:
        candidate = Path(git).resolve().parent.parent / "bin" / "bash.exe"
        if candidate.exists():
            return str(candidate)
    return shutil.which("bash") or "bash"


def _run_hook(world, tool_input, home):
    transcript = world["tmp"] / "transcript.jsonl"
    transcript.write_text(json.dumps(_HIS_RECORD) + "\n" + json.dumps(_HIS_RECORD) + "\n", "utf-8")
    payload = json.dumps(
        {"tool_name": "Read", "tool_input": tool_input, "transcript_path": str(transcript)}
    )
    env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home)}
    return subprocess.run(
        [_bash(), HOOK.as_posix()],
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        cwd=str(HOOK.parent.parent.parent),
        timeout=60,
    )


@pytest.mark.skipif(shutil.which("bash") is None, reason="needs bash")
def test_the_hook_script_refuses_the_whole_file_then_passes_the_first_piece(world):
    home = world["tmp"] / "home"
    corpus_dir = home / ".divineos-shared" / "dad_corpus"
    corpus_dir.mkdir(parents=True)
    (corpus_dir / "dad_all.jsonl").write_text(
        world["corpus"].read_text(encoding="utf-8"), encoding="utf-8"
    )
    whole = _run_hook(world, {"file_path": str(world["doc"])}, home)
    assert whole.returncode == 2, (whole.stdout, whole.stderr)
    lo, hi = RANGES[0]
    assert f"offset={lo}" in whole.stderr
    first = _run_hook(
        world, {"file_path": str(world["doc"]), "offset": lo, "limit": hi - lo + 1}, home
    )
    assert first.returncode == 0, (first.stdout, first.stderr)
    lo2, hi2 = RANGES[1]
    second = _run_hook(
        world, {"file_path": str(world["doc"]), "offset": lo2, "limit": hi2 - lo2 + 1}, home
    )
    assert second.returncode == 2
    assert "his next message" in second.stderr
