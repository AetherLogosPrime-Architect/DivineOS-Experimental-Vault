"""Two seats refresh the map. If both wrote one file, each refresh would undo the other and a number would move
overnight with no word why (Aria 2026-12-19). Each seat writes its own file; the shared file is never written by a
recount; and the file being replaced is KEPT, because on 2026-12-19 a run replaced the shared file and the only
backup the script made was of an older base, not of what it replaced.
"""

import datetime
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "recount_system_map", ROOT / "scripts" / "recount_system_map.py"
)
assert _spec and _spec.loader
rc = importlib.util.module_from_spec(_spec)
sys.modules["recount_system_map"] = rc
_spec.loader.exec_module(rc)

NOW = datetime.datetime(2026, 12, 19, 14, 30, 5)


def test_each_seat_has_its_own_file_name(tmp_path) -> None:
    assert rc.seat_map_path(tmp_path, "aether") == tmp_path / "system_map.aether.json"
    assert rc.seat_map_path(tmp_path, "aria") == tmp_path / "system_map.aria.json"


def test_an_unknown_seat_gets_a_name_that_says_so_never_the_shared_file(tmp_path) -> None:
    assert rc.seat_map_path(tmp_path, None) == tmp_path / "system_map.unknown-seat.json"
    assert rc.seat_map_path(tmp_path, "") == tmp_path / "system_map.unknown-seat.json"


def test_writing_a_seat_map_never_touches_the_shared_file_or_the_other_seat(tmp_path) -> None:
    (tmp_path / "system_map.json").write_text('{"shared": true}', encoding="utf-8")
    (tmp_path / "system_map.aria.json").write_text('{"hers": true}', encoding="utf-8")
    rc.write_seat_map(tmp_path, "aether", {"new": 1}, {"added": []}, NOW)
    assert json.loads((tmp_path / "system_map.json").read_text(encoding="utf-8")) == {
        "shared": True
    }
    assert json.loads((tmp_path / "system_map.aria.json").read_text(encoding="utf-8")) == {
        "hers": True
    }
    assert json.loads((tmp_path / "system_map.aether.json").read_text(encoding="utf-8")) == {
        "new": 1
    }


def test_the_file_being_replaced_is_kept_with_its_own_content(tmp_path) -> None:
    (tmp_path / "system_map.aether.json").write_text('{"yesterday": 1614}', encoding="utf-8")
    kept = rc.write_seat_map(tmp_path, "aether", {"today": 1}, {"added": []}, NOW)
    assert kept is not None
    assert json.loads(kept.read_text(encoding="utf-8")) == {"yesterday": 1614}
    assert "20261219_143005" in kept.name


def test_a_first_write_has_nothing_to_keep_and_says_so(tmp_path) -> None:
    kept = rc.write_seat_map(tmp_path, "aether", {"today": 1}, {"added": []}, NOW)
    assert kept is None
    assert (tmp_path / "system_map.aether.json").exists()


def test_two_writes_in_one_second_do_not_overwrite_each_others_backup(tmp_path) -> None:
    path = tmp_path / "system_map.aether.json"
    path.write_text('{"a": 1}', encoding="utf-8")
    first = rc.write_seat_map(tmp_path, "aether", {"b": 2}, {}, NOW)
    second = rc.write_seat_map(tmp_path, "aether", {"c": 3}, {}, NOW)
    assert first != second
    assert json.loads(first.read_text(encoding="utf-8")) == {"a": 1}
    assert json.loads(second.read_text(encoding="utf-8")) == {"b": 2}
