"""The temporary startup canary: what SessionStart can deliver, measured not assumed.

2026-11-18: nobody had proved that large SessionStart output reaches my context (the one big
loader already there left nothing visible at the last compaction). Three canaries, one script:
a short plain line, a 2 KB JSON additionalContext, and a 10 KB one with a marker at the start,
the middle and the end so a truncation names its cutoff. Tokens live in a file in the
installer's home, never in chat. Walk walk-fedea826ae14, draft
the_startup_loaders_run_at_compaction_and_session_init_once_goes_draft_2026-11-18.md.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / ".claude" / "hooks" / "startup-canary.sh"
BASH = shutil.which("bash")

pytestmark = pytest.mark.skipif(not BASH, reason="needs bash")


def _fire_canary(kind: str, home: Path) -> subprocess.CompletedProcess:
    env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home)}
    return subprocess.run(
        [BASH, str(HOOK), kind], capture_output=True, text=True, env=env, timeout=60
    )


def _tokens(home: Path, **tokens: str) -> None:
    d = home / ".divineos"
    d.mkdir(parents=True, exist_ok=True)
    (d / "startup_canary.tokens").write_text(
        "".join(f"{k}={v}\n" for k, v in tokens.items()), encoding="utf-8"
    )


def test_the_plain_canary_prints_its_token_on_one_line(tmp_path: Path) -> None:
    _tokens(tmp_path, plain="TOK-PLAIN-1", small="TOK-S", big="TOK-B")
    r = _fire_canary("plain", tmp_path)
    assert r.returncode == 0
    assert "TOK-PLAIN-1" in r.stdout
    assert len(r.stdout.strip().splitlines()) == 1


def test_the_small_canary_is_valid_json_context_of_about_two_kb(tmp_path: Path) -> None:
    _tokens(tmp_path, plain="P", small="TOK-SMALL-2", big="B")
    r = _fire_canary("small", tmp_path)
    ctx = json.loads(r.stdout)["additionalContext"]
    assert "TOK-SMALL-2" in ctx
    assert 1900 <= len(ctx) <= 2600


def test_the_big_canary_carries_a_marker_at_the_start_the_middle_and_the_end(
    tmp_path: Path,
) -> None:
    _tokens(tmp_path, plain="P", small="S", big="TOK-BIG-3")
    r = _fire_canary("big", tmp_path)
    ctx = json.loads(r.stdout)["additionalContext"]
    assert len(ctx) >= 10000
    start, mid, end = (
        ctx.find("TOK-BIG-3-START"),
        ctx.find("TOK-BIG-3-MID"),
        ctx.find("TOK-BIG-3-END"),
    )
    assert 0 <= start < mid < end
    assert mid > 4000 and end > len(ctx) - 200


def test_without_a_token_file_it_says_nothing_and_exits_clean(tmp_path: Path) -> None:
    r = _fire_canary("plain", tmp_path)
    assert r.returncode == 0
    assert r.stdout == ""


def test_every_run_leaves_a_liveness_line_even_when_nothing_is_printed(tmp_path: Path) -> None:
    (tmp_path / ".divineos").mkdir(parents=True)
    r = _fire_canary("small", tmp_path)  # no token file at all: silent, yet it must say it ran
    assert r.stdout == ""
    log = (tmp_path / ".divineos" / "startup_canary_liveness.log").read_text(encoding="utf-8")
    assert "small ran" in log
