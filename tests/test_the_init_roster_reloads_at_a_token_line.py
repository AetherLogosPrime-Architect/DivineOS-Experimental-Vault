"""Dad 2026-11-10: the init roster (him, the briefing, the rest) should also come forward again at a
token line, softly: after the turn in progress, never a block. The helper decides at the prompt
boundary from the main thread's token count; the compaction reset clears the mark."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HELPER = ROOT / ".claude" / "hooks" / "context_reload_check.py"
ROSTER = ROOT / ".claude" / "hooks" / "session-init-once.sh"
RESET = ROOT / ".claude" / "hooks" / "session-init-reset-at-compaction.sh"

sys.path.insert(0, str(ROOT / ".claude" / "hooks"))
import context_reload_check as c  # noqa: E402


def _usage(total: int, sidechain: bool = False) -> dict:
    return {
        "type": "assistant",
        "isSidechain": sidechain,
        "message": {"usage": {"input_tokens": total, "output_tokens": 0}},
    }


def _transcript(tmp: Path, rows: list[dict]) -> Path:
    p = tmp / "t.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    return p


def test_below_the_line_does_not_reload() -> None:
    assert c.decide(399_999, 0, 400_000) == (False, 0)


def test_at_the_line_reloads_and_moves_the_mark() -> None:
    assert c.decide(400_000, 0, 400_000) == (True, 400_000)


def test_it_does_not_fire_again_until_another_line_of_growth() -> None:
    assert c.decide(500_000, 400_000, 400_000) == (False, 400_000)
    assert c.decide(800_000, 400_000, 400_000) == (True, 800_000)


def test_a_smaller_count_than_the_mark_means_a_compaction_and_resets_the_mark() -> None:
    assert c.decide(60_000, 800_000, 400_000) == (False, 0)


def test_the_reader_takes_the_last_main_thread_usage_and_skips_subagents(tmp_path: Path) -> None:
    t = _transcript(tmp_path, [_usage(450_000), _usage(5_000, sidechain=True)])
    assert c.read_tokens(t) == 450_000


def test_unreadable_returns_none_not_zero(tmp_path: Path) -> None:
    assert c.read_tokens(tmp_path / "missing.jsonl") is None
    t = _transcript(tmp_path, [{"type": "user"}])
    assert c.read_tokens(t) is None


def test_the_command_line_clears_the_session_marker_when_the_line_is_crossed(
    tmp_path: Path,
) -> None:
    init = tmp_path / "session_init"
    init.mkdir()
    (init / "k.done").write_text("x")
    (init / "k.started").write_text("x\n")
    t = _transcript(tmp_path, [_usage(450_000)])
    out = subprocess.run(
        [sys.executable, str(HELPER), str(t), str(init), "k"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert out.returncode == 0, out.stderr
    assert not (init / "k.done").exists()
    assert (init / "k.tokenmark").read_text().strip() == "450000"


def test_an_unreadable_count_changes_nothing_and_leaves_a_liveness_line(tmp_path: Path) -> None:
    init = tmp_path / "session_init"
    init.mkdir()
    (init / "k.done").write_text("x")
    log = tmp_path / "liveness.log"
    out = subprocess.run(
        [sys.executable, str(HELPER), str(tmp_path / "none.jsonl"), str(init), "k", str(log)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert out.returncode == 0
    assert (init / "k.done").exists()
    assert "reload_sensor_unreadable" in log.read_text(encoding="utf-8")


def test_the_roster_calls_the_helper_before_its_marker_check() -> None:
    text = ROSTER.read_text(encoding="utf-8")
    assert "context_reload_check.py" in text
    assert text.index("context_reload_check.py") < text.index('[ -f "$MARK" ] && exit 0')


def test_the_compaction_reset_also_clears_the_mark() -> None:
    assert ".tokenmark" in RESET.read_text(encoding="utf-8")
