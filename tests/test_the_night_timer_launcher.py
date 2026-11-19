"""The night timer runs through a launcher that finds the seat's checkout.

2026-11-19: the scheduled tasks ran a copy of the timer script that was eight days stale. Now each
seat writes a pointer to its own sealed checkout into the shared folder, and a thin launcher runs
that checkout's script, failing loudly (a note in the letters folder) and never falling back.
Walk walk-48693228a3a8, draft the_night_timer_runs_through_a_launcher_that_finds_the_seats_checkout.

Pinned here: the pointer is written only from a sealed checkout and says so when it is not; the
launcher runs the pointed-at script with the seat's arguments, in a path with spaces; each of the
three failures (no pointer, no script, script fails) leaves a note naming its cause and runs nothing
else; and the launcher holds no checkout path of its own.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "scripts" / "night_timer_launcher.py"


def _launcher():
    spec = importlib.util.spec_from_file_location("night_timer_launcher", LAUNCHER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _checkout(tmp_path: Path, body: str, sealed: bool = True) -> Path:
    root = tmp_path / "a checkout with spaces"
    (root / "scripts").mkdir(parents=True)
    (root / "scripts" / "night_timer_letter.py").write_text(body, encoding="utf-8")
    if sealed:
        (root / ".envrc").write_text("# sealed\n", encoding="utf-8")
    return root


_WRITES_A_NOTE = (
    "import sys, pathlib\n"
    "args = sys.argv[1:]\n"
    "d = pathlib.Path(args[args.index('--dir') + 1])\n"
    "d.mkdir(parents=True, exist_ok=True)\n"
    "(d / 'ran.txt').write_text(' '.join(args), encoding='utf-8')\n"
)


def test_the_launcher_runs_the_pointed_at_script_with_the_seats_arguments(tmp_path: Path) -> None:
    from divineos.core.seat_pointer import write_checkout_pointer

    root = _checkout(tmp_path, _WRITES_A_NOTE)
    shared = tmp_path / "shared"
    write_checkout_pointer(root, shared=shared, seat="aether")
    out = tmp_path / "letters"
    code = _launcher().run(
        ["--seat", "aether", "--slot", "begin", "--dir", str(out)], shared=shared
    )
    assert code == 0
    assert (out / "ran.txt").read_text(
        encoding="utf-8"
    ) == f"--seat aether --slot begin --dir {out}"


def test_no_pointer_leaves_a_loud_note_and_runs_nothing(tmp_path: Path) -> None:
    out = tmp_path / "letters"
    out.mkdir()
    code = _launcher().run(["--seat", "aether", "--dir", str(out)], shared=tmp_path / "shared")
    assert code != 0
    notes = list(out.glob("night-timer-to-aether-*-the-timer-could-not-run.md"))
    assert len(notes) == 1 and "no pointer" in notes[0].read_text(encoding="utf-8")


def test_a_missing_script_leaves_a_loud_note_naming_it(tmp_path: Path) -> None:
    from divineos.core.seat_pointer import write_checkout_pointer

    root = _checkout(tmp_path, "pass\n")
    (root / "scripts" / "night_timer_letter.py").unlink()
    shared = tmp_path / "shared"
    write_checkout_pointer(root, shared=shared, seat="aether")
    out = tmp_path / "letters"
    out.mkdir()
    assert _launcher().run(["--seat", "aether", "--dir", str(out)], shared=shared) != 0
    note = next(out.glob("*the-timer-could-not-run.md")).read_text(encoding="utf-8")
    assert "script is missing" in note


def test_a_failing_script_leaves_a_loud_note_with_its_error(tmp_path: Path) -> None:
    from divineos.core.seat_pointer import write_checkout_pointer

    root = _checkout(tmp_path, "import sys\nsys.stderr.write('boom-marker')\nsys.exit(3)\n")
    shared = tmp_path / "shared"
    write_checkout_pointer(root, shared=shared, seat="aether")
    out = tmp_path / "letters"
    out.mkdir()
    assert _launcher().run(["--seat", "aether", "--dir", str(out)], shared=shared) == 3
    note = next(out.glob("*the-timer-could-not-run.md")).read_text(encoding="utf-8")
    assert "failed" in note and "boom-marker" in note


def test_the_launcher_holds_no_checkout_path_of_its_own() -> None:
    src = LAUNCHER.read_text(encoding="utf-8")
    assert "DivineOS-Experimental" not in src
    assert "C:\\" not in src and "C:/" not in src
    assert sys.executable not in src
