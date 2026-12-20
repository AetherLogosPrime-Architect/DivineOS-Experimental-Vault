"""The map readers open this seat's own System Map file first (Dad 2026-12-19, the captain's order: the map must be trustworthy).

The sleep recount now writes `system_map.<seat>.json` and never the shared `system_map.json`, so the cards and the briefing block that read only
the shared file were reading a stale picture while a fresh one sat next to it. These tests pin the reading order: this seat's file when it exists,
the shared file only when this seat has none yet, and a broken seat file is loud and never quietly replaced by the old shared one.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import map_cards as mc


def _map(as_of: str) -> dict:
    return {
        "as_of": as_of,
        "families": [
            {"title": "F", "systems": [{"name": "S", "what": "w", "why": "y", "members": []}]}
        ],
    }


def _write(path: Path, as_of: str) -> None:
    path.write_text(json.dumps(_map(as_of)), encoding="utf-8")


@pytest.fixture
def maps_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("DIVINEOS_MAPS_DIR", str(tmp_path))
    monkeypatch.setattr(mc, "_this_seat", lambda: "aether")
    return tmp_path


def test_this_seats_file_is_read_when_it_exists_not_the_older_shared_one(maps_home: Path) -> None:
    _write(maps_home / "system_map.json", "2026-12-19 old shared")
    _write(maps_home / "system_map.aether.json", "2026-12-19 fresh recount")
    assert mc.load_system()["as_of"] == "2026-12-19 fresh recount"


def test_another_seats_file_is_never_read_as_mine(maps_home: Path) -> None:
    _write(maps_home / "system_map.json", "shared")
    _write(maps_home / "system_map.aria.json", "hers")
    assert mc.load_system()["as_of"] == "shared"


def test_a_seat_with_no_file_yet_reads_the_shared_one(maps_home: Path) -> None:
    _write(maps_home / "system_map.json", "shared")
    assert mc.load_system()["as_of"] == "shared"


def test_a_seat_that_cannot_be_told_reads_the_shared_one(
    maps_home: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(mc, "_this_seat", lambda: None)
    _write(maps_home / "system_map.json", "shared")
    _write(maps_home / "system_map.aether.json", "mine")
    assert mc.load_system()["as_of"] == "shared"


def test_a_broken_seat_file_is_loud_and_never_replaced_by_the_stale_shared_file(
    maps_home: Path,
) -> None:
    _write(maps_home / "system_map.json", "stale shared that must not speak")
    (maps_home / "system_map.aether.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(mc.MapUnreadable):
        mc.load_system()


def test_an_explicit_path_is_read_as_given(maps_home: Path, tmp_path: Path) -> None:
    other = tmp_path / "elsewhere.json"
    _write(other, "explicit")
    _write(maps_home / "system_map.aether.json", "mine")
    assert mc.load_system(other)["as_of"] == "explicit"
