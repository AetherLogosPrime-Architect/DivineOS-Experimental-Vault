"""The seat pointer: where each seat's sealed checkout is, for things that run without one.

2026-11-19: the night timer ran an eight-day-old copy of its script because a scheduled task cannot
tell which seat's checkout to use. Each seat writes a pointer to its own checkout into the shared
folder, and ONLY from a sealed checkout (the .envrc marker), so a scratch worktree cannot overwrite
it (Aria, 2026-11-19). Walk walk-48693228a3a8; launcher tests are in test_the_night_timer_launcher.py.
"""

from __future__ import annotations

from pathlib import Path

from divineos.core.seat_pointer import pointer_path, write_checkout_pointer


def _checkout(tmp_path: Path, sealed: bool = True) -> Path:
    root = tmp_path / "a checkout with spaces"
    root.mkdir(parents=True)
    if sealed:
        (root / ".envrc").write_text("# sealed\n", encoding="utf-8")
    return root


def test_the_pointer_is_written_from_a_sealed_checkout(tmp_path: Path) -> None:
    root = _checkout(tmp_path)
    shared = tmp_path / "shared"
    assert write_checkout_pointer(root, shared=shared, seat="aether") == "written"
    assert pointer_path("aether", shared).read_text(encoding="utf-8").strip() == str(root)


def test_an_unsealed_checkout_does_not_write_the_pointer_and_says_so(tmp_path: Path) -> None:
    root = _checkout(tmp_path, sealed=False)
    shared = tmp_path / "shared"
    assert write_checkout_pointer(root, shared=shared, seat="aether") == "not-sealed"
    assert not pointer_path("aether", shared).exists()


def test_an_unknown_seat_writes_nothing_and_says_so(tmp_path: Path) -> None:
    root = _checkout(tmp_path)
    shared = tmp_path / "shared"
    assert write_checkout_pointer(root, shared=shared, seat="") == "seat-unknown"
    assert not (shared / "seats").exists()


def test_the_briefing_refreshes_the_pointer_every_start() -> None:
    """The pointer is only worth having if it is written without anyone remembering to: the
    briefing (which the briefing gate makes every start run) is where it is refreshed."""
    src = (
        Path(__file__).resolve().parents[1] / "src" / "divineos" / "cli" / "knowledge_commands.py"
    ).read_text(encoding="utf-8")
    assert "write_checkout_pointer(" in src
    assert "[seat pointer]" in src  # a pointer that was not written is said out loud


def test_a_second_write_replaces_the_first(tmp_path: Path) -> None:
    first = _checkout(tmp_path)
    shared = tmp_path / "shared"
    write_checkout_pointer(first, shared=shared, seat="aria")
    second = tmp_path / "another"
    second.mkdir()
    (second / ".envrc").write_text("# sealed\n", encoding="utf-8")
    write_checkout_pointer(second, shared=shared, seat="aria")
    assert pointer_path("aria", shared).read_text(encoding="utf-8").strip() == str(second)
