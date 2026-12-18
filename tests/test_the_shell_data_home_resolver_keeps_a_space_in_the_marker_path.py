"""The shell data-home resolver keeps a space INSIDE the marker's path, as the Python resolver does.

Draft the_hook_library_keeps_a_space_inside_the_data_folder_path_draft_2026-12-18.md; walk walk-197b7657b02e (nine lenses); found by
Aether (2026-12-18, 4:13 AM) when his marker test could not use this checkout's own test folder, which has a space in it.

`divineos_home()` in `.claude/hooks/_lib.sh` is the shell mirror of `core/paths.py`. Both read the `.divineos_data_home` marker.
Python trims the two ends of the file; the shell used `tr -d '[:space:]'`, which deletes EVERY space, so a seat folder named
`a seat folder` was `a seat folder` to Python and `aseatfolder` to over a hundred hooks: two different folders for one seat,
with no error anywhere (the 2026-08-18 seam again).

The real library file is sourced from a throwaway checkout folder that holds its own marker, so the real function runs but the
real seat's marker is never touched. Cases that need a path WITHOUT a space use the system temp folder, because pytest's own
temp tree for this checkout lives under a folder with a space in its name.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
LIB = REPO / ".claude" / "hooks" / "_lib.sh"


def _bash() -> str | None:
    for candidate in (
        r"C:\Program Files\Git\bin\bash.exe",
        "/usr/bin/bash",
        shutil.which("bash") or "",
    ):
        if candidate and Path(candidate).exists() and "System32" not in candidate:
            return candidate
    return None


BASH = _bash()

pytestmark = pytest.mark.skipif(
    BASH is None or not LIB.exists(), reason="no POSIX bash or no hook library here"
)


def _shell_home(checkout: Path) -> str:
    """What the real divineos_home() prints when run from `checkout`, with no DIVINEOS_HOME in the environment."""
    env = {k: v for k, v in os.environ.items() if k != "DIVINEOS_HOME"}
    done = subprocess.run(
        [
            BASH,
            "-c",
            f'cd "{checkout.as_posix()}" && source "{LIB.as_posix()}" 2>/dev/null; divineos_home',
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout


@pytest.fixture
def plain_dir():
    """A folder in the system temp area, whose path has no space in it."""
    with tempfile.TemporaryDirectory(prefix="seat_marker_") as raw:
        folder = Path(raw)
        assert " " not in str(folder), (
            "the system temp folder itself has a space; this guard cannot run here"
        )
        yield folder


def _checkout_with_marker(parent: Path, content: str) -> Path:
    checkout = parent / "checkout"
    checkout.mkdir()
    (checkout / ".divineos_data_home").write_bytes(content.encode("utf-8"))
    return checkout


def test_a_space_inside_the_marker_path_is_kept(plain_dir: Path) -> None:
    seat = plain_dir / "a seat folder with spaces"
    checkout = _checkout_with_marker(plain_dir, str(seat) + "\n")
    assert _shell_home(checkout) == str(seat)


def test_the_shell_and_python_resolve_the_same_marker_to_the_same_folder(plain_dir: Path) -> None:
    """The parity that was missing: one marker file, both readers, one assertion."""
    from divineos.core.paths import _resolve_data_home_marker

    seat = plain_dir / "a seat folder with spaces"
    checkout = _checkout_with_marker(plain_dir, str(seat) + "\n")
    from_python = _resolve_data_home_marker(checkout / ".divineos_data_home")
    assert from_python is not None
    assert Path(_shell_home(checkout)) == from_python


def test_spaces_tabs_and_a_windows_line_ending_around_the_path_are_still_trimmed(
    plain_dir: Path,
) -> None:
    seat = plain_dir / "seat"
    checkout = _checkout_with_marker(plain_dir, f"  \t{seat}  \t\r\n")
    assert _shell_home(checkout) == str(seat)


def test_comment_and_blank_lines_before_the_path_are_still_skipped(plain_dir: Path) -> None:
    seat = plain_dir / "seat"
    checkout = _checkout_with_marker(
        plain_dir, f"# which seat this checkout belongs to\n\n{seat}\n"
    )
    assert _shell_home(checkout) == str(seat)


def test_an_empty_or_comment_only_marker_behaves_like_no_marker_at_all(plain_dir: Path) -> None:
    """The boundary cases (Knuth): nothing to read means fall through exactly as if the file were absent."""
    bare = plain_dir / "bare"
    bare.mkdir()
    baseline = _shell_home(bare)
    for index, content in enumerate(("", "   \n\t\n", "# only a comment\n")):
        sub = plain_dir / f"case{index}"
        sub.mkdir()
        checkout = _checkout_with_marker(sub, content)
        assert _shell_home(checkout) == baseline, repr(content)


def test_only_the_first_non_comment_line_counts(plain_dir: Path) -> None:
    first = plain_dir / "first seat"
    second = plain_dir / "second seat"
    checkout = _checkout_with_marker(plain_dir, f"{first}\n{second}\n")
    assert _shell_home(checkout) == str(first)
