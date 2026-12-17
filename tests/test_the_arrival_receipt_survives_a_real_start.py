"""The arrival receipt on the shape of a REAL start, not the shape I first imagined.

Aether ran my reader on his own real transcript (2026-12-16) and found a good day called bad:
a real request holds the start hooks as several markers in ONE text, one per hook, and the
loader's block is not the last one, so a region cut at the LAST marker never contained the
loader's opening line and a healthy start came out ``recognised_only``. He found a second
fault the same way: grouping hook records by a 30-second gap can split ONE slow start in two.

The record shapes below are copied from his control (the hook attachment with ``hookKinds`` and
``durationMs``, the ``api-request-blob``). One thing is built differently from his control, and
deliberately: his slow hook carried the same 1300 ms duration as the fast ones, which a real slow
hook cannot have. A hook's record is stamped when it FINISHED, so a slow hook has a long
``durationMs`` and ``timestamp - durationMs`` (when it was launched) is the same for every hook of
one start. That launch time is the grouping key now.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from divineos.core import arrival_receipt as ar

T0 = datetime(2026, 12, 16, 20, 0, 0, tzinfo=timezone.utc)
OPENER = "# Andrew -- Character Sheet (canonical)"
LOADER_OUT = OPENER + "\n\n## Who Andrew is to me\nplain body text of the page\n"
JSON_OUT = (
    '{"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": "# Andrew"}}'
)
CTRL = {
    1: "## CHECKOUT vs MAIN: 61 commits BEHIND origin/main.\nrest",
    3: "[goal] new stretch: goals set before now no longer count\nrest",
    4: "[maps] You have two maps, built for Dad and for you.\nrest",
}


@pytest.fixture()
def settings(tmp_path: Path) -> Path:
    cmds = [
        "bash .claude/hooks/session-start-a.sh",
        "bash .claude/hooks/load-character-sheet.sh",
        "bash .claude/hooks/session-start-c.sh",
        "bash .claude/hooks/session-start-d.sh",
    ]
    path = tmp_path / "settings.json"
    path.write_text(
        json.dumps(
            {
                "hooks": {
                    "SessionStart": [{"hooks": [{"type": "command", "command": c} for c in cmds]}]
                }
            }
        ),
        encoding="utf-8",
    )
    return path


def _stamp(sec: float) -> str:
    return (T0 + timedelta(seconds=sec)).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def _hook(place: int, stdout: str, launched: float, took: float = 1.3, marked: bool = True) -> dict:
    """One start hook as the harness records it: stamped when it FINISHED, with how long it took."""
    att = {
        "type": "hook_success",
        "hookName": "SessionStart:compact",
        "toolUseID": f"id-{place}-{launched}",
        "hookEvent": "SessionStart",
        "content": stdout,
        "stdout": stdout,
        "stderr": "",
        "exitCode": 0,
        "command": f"command hook {place}",
        "durationMs": int(took * 1000),
    }
    if marked:
        att["hookKinds"] = ["ProjectHookText"]
    return {
        "attachment": att,
        "type": "attachment",
        "uuid": f"u-{place}-{launched}",
        "timestamp": _stamp(launched + took),
    }


def _blob(text: str, digest: str = "h1") -> dict:
    return {
        "type": "api-request-blob",
        "sessionId": "s",
        "hash": digest,
        "message": {"role": "system", "content": [{"type": "text", "text": text}]},
    }


def _block(parts: list[str]) -> str:
    """What a real request carries: one marker per marked hook, each followed by that hook's stdout."""
    return "\n\n".join(f"SessionStart:compact hook success: {p}" for p in parts)


def _start(loader_out: str | None, launched: float = 0.0, marked: bool = True) -> list[dict]:
    hooks = [_hook(1, CTRL[1], launched)]
    if loader_out is not None:
        hooks.append(_hook(2, loader_out, launched, marked=marked))
    hooks += [_hook(3, CTRL[3], launched), _hook(4, CTRL[4], launched)]
    return hooks


def _run(tmp_path: Path, settings: Path, records: list[dict]) -> ar.Receipt:
    path = tmp_path / "t.jsonl"
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")
    return ar.check(path, settings)


def test_a_good_day_says_arrived_when_the_loader_is_not_the_last_block(tmp_path, settings):
    got = _run(
        tmp_path,
        settings,
        _start(LOADER_OUT) + [_blob(_block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]]))],
    )
    assert got.kind == ar.ARRIVED, got.reason


def test_a_good_day_that_follows_an_old_bad_one_says_arrived(tmp_path, settings):
    records = (
        _start(JSON_OUT, launched=0, marked=False)
        + [_blob(_block([CTRL[1], CTRL[3], CTRL[4]]), "old")]
        + _start(LOADER_OUT, launched=600)
        + [_blob(_block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]]), "new")]
    )
    assert _run(tmp_path, settings, records).kind == ar.ARRIVED


@pytest.mark.parametrize("gap", [20, 29, 31, 45, 90])
def test_one_slow_start_hook_does_not_split_the_start(tmp_path, settings, gap):
    """The last hook runs ``gap`` seconds longer than the rest, finishing long after the loader.

    It was launched with the others, so its launch time matches theirs; a gap-in-finishing-times
    rule cut the start in two and then accused the loader of never running."""
    slow = [
        _hook(1, CTRL[1], 0),
        _hook(2, LOADER_OUT, 0),
        _hook(3, CTRL[3], 0),
        _hook(4, CTRL[4], 0, took=1.3 + gap),
    ]
    got = _run(tmp_path, settings, slow + [_blob(_block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]]))])
    assert got.kind == ar.ARRIVED, got.reason


def test_two_starts_a_minute_apart_stay_two_starts(tmp_path, settings):
    """The control for the launch-time key: it must still tell two real starts apart."""
    records = (
        _start(LOADER_OUT, launched=0)
        + [_blob(_block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]]), "old")]
        + _start(JSON_OUT, launched=60, marked=False)
        + [_blob(_block([CTRL[1], CTRL[3], CTRL[4]]), "new")]
    )
    assert _run(tmp_path, settings, records).kind == ar.DID_NOT_ARRIVE


def test_the_old_json_loader_is_still_called_missing(tmp_path, settings):
    got = _run(
        tmp_path,
        settings,
        _start(JSON_OUT, marked=False) + [_blob(_block([CTRL[1], CTRL[3], CTRL[4]]))],
    )
    assert got.kind == ar.DID_NOT_ARRIVE


def test_marked_but_not_sent_is_recognised_only(tmp_path, settings):
    got = _run(
        tmp_path, settings, _start(LOADER_OUT) + [_blob(_block([CTRL[1], CTRL[3], CTRL[4]]))]
    )
    assert got.kind == ar.RECOGNISED_ONLY


def test_a_blind_request_is_never_an_absence(tmp_path, settings):
    got = _run(
        tmp_path,
        settings,
        _start(LOADER_OUT)
        + [_blob("SessionStart:compact hook success: nothing useful here at all")],
    )
    assert got.kind == ar.COULD_NOT_TELL


def test_a_summary_quoting_the_marker_is_not_a_start_block(tmp_path, settings):
    """The look-alike: a marker and the page's opener quoted in prose, with no other hook's line after it."""
    lookalike = "A summary quoting SessionStart:compact hook success: and the page " + OPENER
    got = _run(tmp_path, settings, _start(JSON_OUT, marked=False) + [_blob(lookalike)])
    assert got.kind == ar.COULD_NOT_TELL


def test_a_lookalike_before_the_real_request_does_not_hide_a_real_absence(tmp_path, settings):
    records = _start(JSON_OUT, marked=False) + [
        _blob("summary quoting SessionStart:compact hook success: x " + OPENER, "l"),
        _blob(_block([CTRL[1], CTRL[3], CTRL[4]]), "r"),
    ]
    assert _run(tmp_path, settings, records).kind == ar.DID_NOT_ARRIVE


def test_the_opener_only_before_the_marker_does_not_count(tmp_path, settings):
    """A compaction summary quoting the page ahead of the real block must not make the page 'arrive'."""
    got = _run(
        tmp_path,
        settings,
        _start(LOADER_OUT)
        + [_blob(OPENER + "\nsummary text\n" + _block([CTRL[1], CTRL[3], CTRL[4]]))],
    )
    assert got.kind == ar.RECOGNISED_ONLY


def test_the_opener_in_prose_after_a_real_marker_does_not_count(tmp_path, settings):
    """The opener quoted AFTER the start's real blocks, but not directly behind a marker.

    A reader that only asked 'is the opener somewhere after the first marker' would call this
    arrived. The page is in a request only when a marker is immediately followed by it. With prose after
    the last block, that block no longer ends where its hook's output ends, so the request is not shown to
    carry the start at all: could-not-tell, which is the fail-closed answer and never arrived."""
    text = _block([CTRL[1], CTRL[3], CTRL[4]]) + "\n\nlater, in prose, someone quoted " + OPENER
    got = _run(tmp_path, settings, _start(LOADER_OUT) + [_blob(text)])
    assert got.kind == ar.COULD_NOT_TELL, got.reason


def test_two_quoted_blocks_with_no_real_start_block_are_not_a_good_day(tmp_path, settings):
    """Aether's case L2 (2026-12-17): a summary quotes the loader's exact opening line behind a marker and
    another hook's exact line behind a marker, and there is no real start block at all.

    A rule that asks only 'is the opener behind a marker, and is any other hook's line behind a marker'
    calls that ARRIVED, which is a bad day called good and hides the failure. The real request carries
    EVERY marked hook's first line behind its own marker, so two quoted lines out of three do not make a start."""
    quoted = (
        "A handoff note discussing markers: "
        f"SessionStart:compact hook success: {OPENER} "
        f"and SessionStart:compact hook success: {CTRL[1].splitlines()[0]} in prose."
    )
    got = _run(tmp_path, settings, _start(LOADER_OUT) + [_blob(quoted)])
    assert got.kind == ar.COULD_NOT_TELL, got.reason


def test_a_quoted_loader_line_beside_a_real_block_that_lacks_it_is_not_a_good_day(
    tmp_path, settings
):
    """Aether's case L (2026-12-17): the real start block is present with the loader missing, and a summary in
    the same text quotes the loader's exact opening line behind a marker.

    Every expected line is then behind SOME marker. What a quote cannot fake is the length: a real block runs
    from its marker to the next marker for exactly as long as that hook's recorded output, within a few
    characters (measured on both seats: 11 of 11 blocks on his, the loader at 9,021 against 9,023 on mine)."""
    summary = f"Earlier note: SessionStart:compact hook success: {OPENER} (quoted in prose)."
    real_without_loader = _block([CTRL[1], CTRL[3], CTRL[4]])
    got = _run(
        tmp_path,
        settings,
        _start(LOADER_OUT) + [_blob(summary + "\n\n" + real_without_loader)],
    )
    assert got.kind != ar.ARRIVED, got.reason


def test_a_quoted_loader_line_as_the_last_marker_is_not_a_good_day(tmp_path, settings):
    """The same forgery placed AFTER the real blocks, so it is the last marker and has the rest of the text
    behind it. A rule that let the last block run 'at least' its length would pass this."""
    real_without_loader = _block([CTRL[1], CTRL[3], CTRL[4]])
    tail = f"\n\nlater in the note: SessionStart:compact hook success: {OPENER} " + "x" * 12000
    got = _run(tmp_path, settings, _start(LOADER_OUT) + [_blob(real_without_loader + tail)])
    assert got.kind != ar.ARRIVED, got.reason


def test_a_real_block_survives_a_few_characters_of_trimming(tmp_path, settings):
    """The recorded output and the request text differ by a character or two (a trailing newline, CRLF),
    measured at +1, 0, -2, +2 on real blocks. The check must not be tighter than the real wobble."""
    padded = LOADER_OUT + "\n\n"
    got = _run(
        tmp_path,
        settings,
        _start(padded) + [_blob(_block([CTRL[1], LOADER_OUT.rstrip(), CTRL[3], CTRL[4]]))],
    )
    assert got.kind == ar.ARRIVED, got.reason


def test_a_block_much_shorter_than_its_hooks_output_is_not_that_block(tmp_path, settings):
    """A block far shorter than the hook printed is not that hook's block."""
    short_loader = OPENER + "\n(cut)"
    got = _run(
        tmp_path,
        settings,
        _start(LOADER_OUT) + [_blob(_block([CTRL[1], short_loader, CTRL[3], CTRL[4]]))],
    )
    assert got.kind != ar.ARRIVED, got.reason


def test_a_request_missing_one_of_the_other_hooks_blocks_is_never_an_absence(tmp_path, settings):
    """If only some of the other hooks' blocks are in the request, the request is not shown to carry this start,
    so neither 'arrived' nor 'did not arrive' can be said."""
    got = _run(
        tmp_path, settings, _start(LOADER_OUT) + [_blob(_block([CTRL[1], LOADER_OUT, CTRL[4]]))]
    )
    assert got.kind == ar.COULD_NOT_TELL, got.reason


def test_a_hook_that_was_never_marked_is_not_expected_in_the_request(tmp_path, settings):
    """A hook with no ``hookKinds`` printed text the harness did not put in the request, so its absence from
    the request is not a sign of a blind reader."""
    records = [
        _hook(1, CTRL[1], 0),
        _hook(2, LOADER_OUT, 0),
        _hook(3, CTRL[3], 0, marked=False),
        _hook(4, CTRL[4], 0),
        _blob(_block([CTRL[1], LOADER_OUT, CTRL[4]])),
    ]
    assert _run(tmp_path, settings, records).kind == ar.ARRIVED


def test_a_loader_that_never_ran_is_called_missing(tmp_path, settings):
    got = _run(tmp_path, settings, _start(None) + [_blob(_block([CTRL[1], CTRL[3], CTRL[4]]))])
    assert got.kind == ar.DID_NOT_ARRIVE


def test_no_usable_control_is_never_an_absence(tmp_path, settings):
    hooks = [
        _hook(1, "ok", 0),
        _hook(2, LOADER_OUT, 0),
        _hook(3, '{"x": 1}', 0),
        _hook(4, "short", 0),
    ]
    got = _run(tmp_path, settings, hooks + [_blob(_block(["ok", '{"x": 1}', "short"]))])
    assert got.kind == ar.COULD_NOT_TELL


def test_text_after_the_last_block_says_so_and_not_blind_reader(tmp_path, settings):
    """Aether (2026-12-17): failing closed is only safe if the line says WHY. Prose after the last block makes
    that block the wrong length; the sentence must name the length, not claim no hook's line was sent."""
    text = (
        _block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]])
        + "\n\nsome text that follows the hook blocks"
    )
    got = _run(tmp_path, settings, _start(LOADER_OUT) + [_blob(text)])
    assert got.kind == ar.COULD_NOT_TELL
    assert "length" in got.reason, got.reason
    assert "blind reader" not in got.reason, got.reason


def test_text_after_the_last_block_says_the_block_is_longer(tmp_path, settings):
    """Aether (2026-12-17, on 7b81c4578): 'for instance' is a guess about the cause when the receipt holds the
    number. A block that runs past what the hook printed is LONGER, and the sentence says so."""
    text = (
        _block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]])
        + "\n\nsome text that follows the hook blocks"
    )
    got = _run(tmp_path, settings, _start(LOADER_OUT) + [_blob(text)])
    assert "longer" in got.reason, got.reason
    assert "for instance" not in got.reason, got.reason


def test_a_trimmed_block_says_the_block_is_shorter(tmp_path, settings):
    """The other direction: a hook printed a long block and the request carries only its opening part."""
    long_three = CTRL[3] + "\n" + "x" * 200
    records = [
        _hook(1, CTRL[1], 0),
        _hook(2, LOADER_OUT, 0),
        _hook(3, long_three, 0),
        _hook(4, CTRL[4], 0),
        _blob(_block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]])),
    ]
    got = _run(tmp_path, settings, records)
    assert got.kind == ar.COULD_NOT_TELL, got.reason
    assert "shorter" in got.reason, got.reason
    assert "for instance" not in got.reason, got.reason


def test_the_direction_is_given_only_where_the_block_is_the_wrong_length():
    """The status and the direction come from one comparison and cannot disagree: a whole or absent block has
    no direction, a wrong-length block always has one."""
    line = "[goal] new stretch: goals set before now no longer count"
    printed = line + "\nrest"
    marker = "SessionStart:compact hook success: "
    whole = marker + printed
    assert ar._block_status(whole, line, len(printed)) == ar._WHOLE
    assert ar._length_direction(whole, line, len(printed)) is None
    assert ar._length_direction("no marker here at all", line, len(printed)) is None
    longer = whole + "\n\ntrailing text that is not part of the hook"
    assert ar._block_status(longer, line, len(printed)) == ar._WRONG_LENGTH
    assert ar._length_direction(longer, line, len(printed)) == "longer"
    shorter = marker + line
    assert ar._block_status(shorter, line, len(printed) + 50) == ar._WRONG_LENGTH
    assert ar._length_direction(shorter, line, len(printed) + 50) == "shorter"


def test_blocks_that_disagree_about_direction_name_no_direction():
    """Aether's cold read of 81d5317aa: an older block 30 characters short of the page (970 against 1000) and a
    newer one that ran on for thousands. 'The nearest answers' picked the older one and said shorter, when the
    fault in front of us was the run-on. Where the wrong blocks lie on both sides, no side is named."""
    line = "[goal] new stretch: goals set before now no longer count"
    printed = line + "\n" + "x" * (1000 - len(line) - 1)
    assert len(printed) == 1000
    marker = "SessionStart:compact hook success: "
    older = marker + printed[:970]
    newer = marker + printed + "y" * 5000
    text = older + "\n\n" + newer
    assert ar._block_status(text, line, 1000) == ar._WRONG_LENGTH
    assert ar._length_direction(text, line, 1000) is None


def test_blocks_that_agree_about_direction_still_name_it():
    line = "[goal] new stretch: goals set before now no longer count"
    printed = line + "\n" + "x" * (1000 - len(line) - 1)
    marker = "SessionStart:compact hook success: "
    text = marker + printed + "y" * 300 + "\n\n" + marker + printed + "z" * 6000
    assert ar._length_direction(text, line, 1000) == "longer"
    short_text = marker + printed[:600] + "\n\n" + marker + printed[:200]
    assert ar._length_direction(short_text, line, 1000) == "shorter"


def test_a_request_with_no_hook_line_behind_any_marker_still_says_blind_reader(tmp_path, settings):
    """The older sentence is still the right one when no hook's line is behind a marker at all."""
    got = _run(
        tmp_path,
        settings,
        _start(LOADER_OUT)
        + [_blob("SessionStart:compact hook success: nothing useful here at all")],
    )
    assert got.kind == ar.COULD_NOT_TELL
    assert "blind reader" in got.reason, got.reason


def test_an_opener_behind_a_marker_of_the_wrong_length_says_so(tmp_path, settings):
    """A marker followed by the page's opening line but nowhere near the page's length is a quote. The sentence
    must not claim the opening line is absent from what was sent: it is there, it is just not the page."""
    quote = f"SessionStart:compact hook success: {OPENER} (quoted)"
    text = _block([CTRL[1], CTRL[3], CTRL[4]]) + "\n\n" + quote
    got = _run(tmp_path, settings, _start(LOADER_OUT) + [_blob(text)])
    assert got.kind != ar.ARRIVED
    assert "length" in got.reason, got.reason


def test_an_old_good_start_then_a_new_bad_one_says_missing(tmp_path, settings):
    records = (
        _start(LOADER_OUT, launched=0)
        + [_blob(_block([CTRL[1], LOADER_OUT, CTRL[3], CTRL[4]]), "old")]
        + _start(JSON_OUT, launched=600, marked=False)
        + [_blob(_block([CTRL[1], CTRL[3], CTRL[4]]), "new")]
    )
    assert _run(tmp_path, settings, records).kind == ar.DID_NOT_ARRIVE
