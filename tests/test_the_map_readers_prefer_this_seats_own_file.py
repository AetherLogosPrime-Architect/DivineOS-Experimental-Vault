"""The map readers open this seat's own System Map file first (Dad 2026-12-19, the captain's order: the map must be trustworthy).

The sleep recount now writes `system_map.<seat>.json` and never the shared `system_map.json`, so the cards and the briefing block that read only
the shared file were reading a stale picture while a fresh one sat next to it. These tests pin the reading order: this seat's file when it exists,
the shared file only when this seat has none yet, and a broken seat file is loud and never quietly replaced by the old shared one.
"""

from __future__ import annotations

import json
import sys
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


def test_the_briefing_line_names_the_file_it_read_so_two_files_with_one_date_cannot_be_confused(
    maps_home: Path,
) -> None:
    _write(maps_home / "system_map.aether.json", "2026-12-19")
    data = mc.load_system()
    assert data["source_file"] == "system_map.aether.json"
    assert "read from system_map.aether.json" in mc.standing_block(data, None, "2026-12-19")
    _write(maps_home / "system_map.json", "2026-12-19")
    shared = mc.load_system(maps_home / "system_map.json")
    assert "read from system_map.json" in mc.standing_block(shared, None, "2026-12-19")


def test_the_reader_spells_the_seat_file_the_way_the_recount_writes_it(maps_home: Path) -> None:
    import importlib.util

    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "recount_system_map_for_name", root / "scripts" / "recount_system_map.py"
    )
    assert spec and spec.loader
    recount = importlib.util.module_from_spec(spec)
    sys.modules["recount_system_map_for_name"] = (
        recount  # the script defines dataclasses, which look their module up by name
    )
    spec.loader.exec_module(recount)
    written = recount.seat_map_path(maps_home, "aether")
    _write(written, "the recount's own file")
    assert mc.system_map_path() == written


def test_an_explicit_path_is_read_as_given(maps_home: Path, tmp_path: Path) -> None:
    other = tmp_path / "elsewhere.json"
    _write(other, "explicit")
    _write(maps_home / "system_map.aether.json", "mine")
    assert mc.load_system(other)["as_of"] == "explicit"
