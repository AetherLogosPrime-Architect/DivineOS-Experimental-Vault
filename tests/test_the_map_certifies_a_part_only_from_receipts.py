"""Dad 2026-12-19: only structure can earn a star, every part needs certifying, nothing may tell me otherwise.

The recount knows what is REACHABLE (named by a test, a caller, a hook). It has never known what RAN, and the
page's counts read as "working". These tests pin the one rule that stops that: a part is certified only when
five receipts are on record, each one named; a hook is a wire and never certifies; a part with no evidence is
never marked, and says which receipts it is missing.
"""

import importlib.util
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

ALL_RECEIPTS = {
    "tested_red_first": "tests/test_x.py seen red at 1a2b3c4",
    "ran_live_aether": {"on": "2026-12-19", "row": "ran: divineos x -> first line"},
    "ran_live_aria": {"on": "2026-12-19", "row": "ran: divineos x -> first line"},
    "on_main_same_blob": "abc123",
}
DESCRIBED = {
    "n": "core/x.py",
    "p": "Keeps the permanent record.",
    "k": "module",
    "d": "2026-12-01",
    "described": True,
}


def test_a_part_with_every_receipt_and_a_description_is_certified() -> None:
    verdict = rc.certify(DESCRIBED, dict(ALL_RECEIPTS))
    assert verdict == {"certified": True, "missing": []}


def test_a_part_with_no_evidence_is_never_certified_and_names_what_it_lacks() -> None:
    verdict = rc.certify(DESCRIBED, {})
    assert verdict["certified"] is False
    assert verdict["missing"] == [
        "tested_red_first",
        "ran_live_aether",
        "ran_live_aria",
        "on_main_same_blob",
    ]


def test_a_decoy_nothing_names_carries_no_mark_and_misses_all_five() -> None:
    decoy = {
        "n": "core/decoy.py",
        "p": "Not yet described: found at the recount of 2026-12-19.",
        "k": "module",
        "d": "",
        "t": 0,
        "c": 0,
        "w": 0,
        "described": False,
    }
    verdict = rc.certify(decoy, {})
    assert verdict["certified"] is False
    assert len(verdict["missing"]) == 5
    assert verdict["missing"][0] == "described"


def test_a_part_named_by_nothing_is_not_described() -> None:
    cmd = {
        "n": "divineos x",
        "p": "Named by nothing: works only if I remember",
        "k": "command",
        "d": "",
        "described": False,
    }
    assert "described" in rc.certify(cmd, dict(ALL_RECEIPTS))["missing"]


def test_a_hook_never_certifies_even_with_every_receipt() -> None:
    hook = {
        "n": "gate.sh",
        "p": "Stops a thing.",
        "k": "hook",
        "d": "2026-12-01",
        "described": True,
    }
    verdict = rc.certify(hook, dict(ALL_RECEIPTS))
    assert verdict["certified"] is False
    assert verdict["missing"] == ["a hook is a wire; only the structure behind it can be certified"]


def test_a_receipt_from_before_the_files_last_change_no_longer_counts() -> None:
    old = dict(ALL_RECEIPTS)
    old["ran_live_aether"] = {"on": "2026-11-01", "row": "ran: divineos x"}
    part = {**DESCRIBED, "d": "2026-12-01"}
    verdict = rc.certify(part, old)
    assert verdict["certified"] is False
    assert verdict["missing"] == ["ran_live_aether"]


def test_one_seats_run_never_stands_for_the_other() -> None:
    one_seat = {k: v for k, v in ALL_RECEIPTS.items() if k != "ran_live_aria"}
    verdict = rc.certify(DESCRIBED, one_seat)
    assert verdict["certified"] is False
    assert verdict["missing"] == ["ran_live_aria"]


def test_a_recount_marks_every_part_and_counts_the_certified_ones_honestly() -> None:
    old = {
        "as_of": "2026-11-01",
        "limits": "",
        "findings": [],
        "families": [
            {
                "key": "f",
                "title": "Core",
                "blurb": "",
                "systems": [
                    {
                        "name": "s",
                        "what": "",
                        "why": "",
                        "members": [
                            {
                                "n": "core/x.py",
                                "p": "Keeps the permanent record.",
                                "k": "module",
                                "fx": [],
                                "d": "",
                                "t": 0,
                                "c": 0,
                                "w": 0,
                                "mode": "part",
                            },
                        ],
                    }
                ],
            }
        ],
    }
    house = rc.House(
        modules=["core/x.py"],
        src_texts={"core/x.py": ""},
        test_texts={},
        runner_texts={},
        last_changed={},
        open_pr_touches={},
        hook_files=[],
        hook_events={},
        router_children=set(),
        hook_start_counts={},
        own_logs={},
        commands=[],
        fires_texts={},
        message_texts={},
    )
    new, _ = rc.recount(old, house, "2026-12-19")
    parts = [m for f in new["families"] for sy in f["systems"] for m in sy["members"]]
    assert parts and all("cert" in m for m in parts)
    assert new["states"]["parts"] == 1 and new["states"]["certified"] == 0
    # the one number Dad watches: how many parts are missing each receipt, so a flat zero is read as a count
    # of work not yet done, never as the map failing
    assert new["states"]["missing"] == {
        "described": 0,
        "tested_red_first": 1,
        "ran_live_aether": 1,
        "ran_live_aria": 1,
        "on_main_same_blob": 1,
    }

    house.evidence = {"core/x.py": dict(ALL_RECEIPTS)}
    new, _ = rc.recount(old, house, "2026-12-19")
    assert new["states"]["parts"] == 1 and new["states"]["certified"] == 1
    assert all(n == 0 for n in new["states"]["missing"].values())
