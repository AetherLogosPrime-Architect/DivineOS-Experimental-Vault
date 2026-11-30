"""The briefing command fails loud when it cannot run or cannot mint its id.

Written BEFORE the module it tests (``divineos.core.briefing_guard``), so it fails first on one thing: the module
does not exist yet. The plan and Aria's holes: docs/drafts/the_briefing_command_fails_loud_when_it_cannot_run_or_
cannot_mint_its_id_draft_2026-11-30.md (walk-b5299cd0cd29).

The rule under every test: a failure SPEAKS, and speaking never clears anything and never looks like the banner.
The banner pattern is asked of the REAL oracle, ``compaction_marker._BANNER`` and ``clear_if_loaded``.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import click
import pytest

from divineos.core import compaction_marker as cm
from divineos.core.briefing_guard import break_banner, guarded, no_id_line, render_failure_block

BANNER = "=== BRIEFING-ID: " + "a" * 32 + " ==="


@pytest.fixture()
def hud(tmp_path):
    return tmp_path


def _speak(lines):
    return lambda text: lines.append(text)


def _boom(exc):
    def run():
        raise exc

    return run


def test_a_failure_prints_a_named_block_with_the_reason_and_still_raises_the_original(hud):
    said: list[str] = []
    with pytest.raises(ValueError, match="the database is gone"):
        guarded(_boom(ValueError("the database is gone")), hud_dir=hud, out=_speak(said))
    text = "\n".join(said)
    assert "THE BRIEFING COULD NOT RUN" in text
    assert "ValueError" in text and "the database is gone" in text


def test_the_block_says_only_what_is_always_true_and_names_the_unlock(hud):
    text = render_failure_block(RuntimeError("x"), hud)
    assert "This failure clears nothing." in text
    assert cm.unlock_sentence(hud / cm.MARKER_NAME) in text


def test_a_failure_after_the_banner_printed_never_claims_that_no_id_was_minted(hud):
    """Aria's hole 2: the banner prints late in the body. If the body fails after it, an id WAS minted, and the
    block must not say otherwise. Only the clear step decides what the marker does."""
    cm.write_marker(hud, "2026-11-29T22:26:40.488Z", "s")
    said: list[str] = []

    def prints_banner_then_fails():
        said.append(BANNER)
        raise RuntimeError("late failure")

    with pytest.raises(RuntimeError):
        guarded(prints_banner_then_fails, hud_dir=hud, out=_speak(said))
    block = "\n".join(said[1:])
    assert "no briefing id was minted" not in block.lower()
    assert "This failure clears nothing." in block
    assert (
        hud / cm.MARKER_NAME
    ).exists()  # the guard itself never clears; the clear step reads the banner


def test_the_id_line_helper_never_raises_even_when_the_hud_lookup_itself_is_what_broke(
    monkeypatch, tmp_path
):
    """Aria's hole 1: the old handler could not fail (it returned ''). The new one must not be able to either."""
    from divineos.cli import knowledge_commands
    from divineos.core import _hud_io, briefing_id

    def boom(*_a, **_k):
        raise RuntimeError("mint failed")

    monkeypatch.setattr(briefing_id, "issue_briefing_id", boom)
    monkeypatch.setattr(_hud_io, "_get_hud_dir", boom)
    line = knowledge_commands._issue_briefing_id_line()
    assert "NO BRIEFING ID WAS MINTED" in line
    assert not cm._BANNER.search(line)
    # and the fallback fed to the real clear clears nothing
    cm.write_marker(tmp_path, "2026-11-29T22:26:40.488Z", "s")
    assert cm.clear_if_loaded(tmp_path, "Bash", {"command": cm.ACCEPTED_COMMAND}, line) is False


@pytest.mark.parametrize(
    "exc",
    [
        click.exceptions.Exit(0),
        click.exceptions.Exit(2),
        click.Abort(),
        click.ClickException("usage"),
    ],
)
def test_a_normal_click_exit_prints_no_failure_block(hud, exc):
    said: list[str] = []
    with pytest.raises(type(exc)):
        guarded(_boom(exc), hud_dir=hud, out=_speak(said))
    assert said == []


def test_a_clean_run_adds_no_output_and_returns_its_value(hud):
    said: list[str] = []
    assert guarded(lambda: 7, hud_dir=hud, out=_speak(said)) == 7
    assert said == []


def test_system_exit_and_keyboard_interrupt_are_not_dressed_as_failures(hud):
    said: list[str] = []
    with pytest.raises(SystemExit):
        guarded(_boom(SystemExit(0)), hud_dir=hud, out=_speak(said))
    with pytest.raises(KeyboardInterrupt):
        guarded(_boom(KeyboardInterrupt()), hud_dir=hud, out=_speak(said))
    assert said == []


def test_a_fake_banner_inside_the_message_is_broken_before_it_is_printed(hud):
    said: list[str] = []
    with pytest.raises(RuntimeError):
        guarded(_boom(RuntimeError("the tool said " + BANNER)), hud_dir=hud, out=_speak(said))
    assert not cm._BANNER.search("\n".join(said))


def test_break_banner_removes_every_match_and_leaves_other_text_alone():
    assert not cm._BANNER.search(break_banner("a " + BANNER + " b " + BANNER))
    assert break_banner("nothing to break here") == "nothing to break here"


def test_every_loud_line_clears_nothing_when_fed_to_the_real_clear(hud):
    cm.write_marker(hud, "2026-11-29T22:26:40.488Z", "s")
    lines = [
        render_failure_block(RuntimeError("fail " + BANNER), hud),
        render_failure_block(ValueError("x"), hud),
        no_id_line(RuntimeError("mint " + BANNER), hud),
        no_id_line(OSError("read-only"), hud),
    ]
    for line in lines:
        assert cm.clear_if_loaded(hud, "Bash", {"command": cm.ACCEPTED_COMMAND}, line) is False
    assert (hud / cm.MARKER_NAME).exists()


def test_with_a_standing_marker_the_block_says_so_and_that_it_stays(hud):
    cm.write_marker(hud, "2026-11-29T22:26:40.488Z", "s")
    text = render_failure_block(RuntimeError("x"), hud)
    assert "stands" in text and "stays standing" in text


def test_with_no_marker_the_block_claims_no_lock(hud):
    text = render_failure_block(RuntimeError("x"), hud)
    assert "stays standing" not in text and "stands" not in text


def test_a_marker_that_cannot_be_read_gets_the_same_human_sentence(hud):
    (hud / cm.MARKER_NAME).write_text("{not json", encoding="utf-8")
    assert "could not be read" in render_failure_block(RuntimeError("x"), hud)
    assert "could not be read" in render_failure_block(RuntimeError("x"), hud / "nowhere")


def test_the_guard_never_changes_the_marker(hud):
    cm.write_marker(hud, "2026-11-29T22:26:40.488Z", "s")
    before = (hud / cm.MARKER_NAME).read_text(encoding="utf-8")
    with pytest.raises(ValueError):
        guarded(_boom(ValueError("x")), hud_dir=hud, out=lambda _t: None)
    assert (hud / cm.MARKER_NAME).read_text(encoding="utf-8") == before


def test_if_the_formatter_fails_a_fixed_line_is_printed_and_the_original_still_raises(
    hud, monkeypatch
):
    import divineos.core.briefing_guard as bg

    def broken(*_a, **_k):
        raise RuntimeError("formatter exploded")

    monkeypatch.setattr(bg, "render_failure_block", broken)
    said: list[str] = []
    with pytest.raises(ValueError, match="the real failure"):
        guarded(_boom(ValueError("the real failure")), hud_dir=hud, out=_speak(said))
    assert said and "COULD NOT RUN" in "\n".join(said)
    assert not cm._BANNER.search("\n".join(said))


def test_a_closed_stdout_never_raises_a_second_error(hud):
    def dead(_text):
        raise BrokenPipeError("stdout is closed")

    with pytest.raises(ValueError, match="the first failure"):
        guarded(_boom(ValueError("the first failure")), hud_dir=hud, out=dead)


def test_a_failure_inside_the_guard_does_not_loop(hud):
    calls: list[int] = []

    def out(_text):
        calls.append(1)
        raise RuntimeError("the printer failed")

    with pytest.raises(ValueError):
        guarded(_boom(ValueError("x")), hud_dir=hud, out=out)
    assert len(calls) <= 2


def test_the_no_id_line_says_why_and_is_not_a_banner(hud):
    line = no_id_line(RuntimeError("logbook unreadable"), hud)
    assert "NO BRIEFING ID WAS MINTED" in line
    assert "RuntimeError" in line and "logbook unreadable" in line
    assert not cm._BANNER.search(line)


def test_a_failed_mint_prints_the_loud_line_from_the_real_command_helper(monkeypatch):
    from divineos.cli import knowledge_commands
    from divineos.core import briefing_id

    def boom(*_a, **_k):
        raise RuntimeError("logbook unreadable")

    monkeypatch.setattr(briefing_id, "issue_briefing_id", boom)
    line = knowledge_commands._issue_briefing_id_line()
    assert "NO BRIEFING ID WAS MINTED" in line
    assert not cm._BANNER.search(line)


def test_a_text_file_for_a_database_makes_the_real_command_speak_and_exit_one(tmp_path):
    db = tmp_path / "test.db"
    db.write_text("garbage, not a sqlite file", encoding="utf-8")
    # the child must import THIS checkout's code, not another editable install on the machine
    src = str(Path(cm.__file__).resolve().parents[2])
    env = dict(os.environ, DIVINEOS_DB=str(db), DIVINEOS_HOME=str(tmp_path), PYTHONPATH=src)
    done = subprocess.run(
        [sys.executable, "-m", "divineos", "briefing"],
        env=env,
        capture_output=True,
        text=True,
        timeout=110,
        check=False,
    )
    assert done.returncode == 1
    assert "THE BRIEFING COULD NOT RUN" in done.stdout
    assert "DatabaseError" in done.stdout
    assert not cm._BANNER.search(done.stdout)
