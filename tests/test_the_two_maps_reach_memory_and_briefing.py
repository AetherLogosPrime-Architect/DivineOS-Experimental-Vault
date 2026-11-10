"""Dad 2026-11-10: both maps must be linked directly into my memory and my briefing, never again
should I be unaware of the system I inhabit. The maps' data lives in two artifact pages; a script
reads it into files, cards are made from the files, a lane in the memory link brings a card by
meaning, and the briefing carries a standing block that says plainly how old the maps are."""

import importlib.util
import json
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

_spec = importlib.util.spec_from_file_location(
    "extract_map_data", ROOT / "scripts" / "extract_map_data.py"
)
assert _spec and _spec.loader
ex = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ex)

from divineos.core import map_cards as mc  # noqa: E402

SYSTEM_PAGE_DATA = {
    "limits": "Counted October 28, 2026; it does not update itself yet.",
    "window": "2026-10-27",
    "ci": "success",
    "ci_date": "2026-10-29",
}
FAMS = [
    {
        "key": "guards",
        "title": "Guards that stop me",
        "blurb": "Doors that refuse an action.",
        "systems": [
            {
                "name": "The test-run door",
                "what": "Refuses a whole-house test run by hand.",
                "why": "Without it Dad waits twenty minutes.",
                "members": [
                    {
                        "n": "core/full_suite_by_hand.py",
                        "p": "Decides if a command runs every test.",
                        "k": "module",
                        "fx": [835],
                        "d": "2026-10-20",
                        "t": 3,
                        "c": 0,
                        "w": 0,
                        "mode": "part",
                    },
                    {
                        "n": "full-suite-gate.sh",
                        "p": "Runs the door before a command.",
                        "k": "hook",
                        "fx": [],
                        "d": "2026-10-20",
                        "t": 1,
                        "mode": "helper",
                        "e": [],
                        "f": 0,
                    },
                    {
                        "n": "cli/foo.py",
                        "p": "Prints foo.",
                        "k": "command",
                        "fx": [],
                        "d": "",
                        "t": 0,
                        "mode": "manual",
                    },
                ],
            }
        ],
    }
]
FINDINGS = [
    {
        "title": "Manual: 1 command works only if I remember it",
        "tone": "red",
        "text": "Of 3 parts, <b>1</b> is manual.",
    }
]
ASOF = "October 31, 2026, afternoon"


def _page() -> str:
    return (
        "<html><script>\nconst DATA = "
        + json.dumps(SYSTEM_PAGE_DATA)
        + ";\nconst FAMS = "
        + json.dumps(FAMS)
        + ";\nconst FINDINGS = "
        + json.dumps(FINDINGS)
        + ';\nconst ASOF = "'
        + ASOF
        + '";\n</script></html>'
    )


def test_the_extractor_reads_every_family_system_and_part_from_a_page() -> None:
    d = ex.parse_system_page(_page())
    assert d["as_of"] == ASOF
    assert d["families"] == FAMS
    assert d["findings"][0]["text"] == "Of 3 parts, 1 is manual."  # page markup stripped
    assert "does not update itself" in d["limits"]


def test_the_extractor_refuses_a_page_without_the_data_instead_of_writing_an_empty_map() -> None:
    with pytest.raises(ValueError):
        ex.parse_system_page("<html>no data here</html>")


def test_a_change_refresh_updates_status_keeps_the_written_words_and_adds_new_titles_only() -> None:
    old = {
        "as_of": "2026-10-31",
        "source": "x",
        "prs": [
            {
                "n": 1,
                "t": "Old",
                "s": "OPEN",
                "c": "2026-04-05",
                "m": "",
                "x": "2026-04-05",
                "k": "new",
                "is": "what it is",
                "did": "what it did",
            }
        ],
    }
    live = [
        {
            "number": 1,
            "title": "Old",
            "state": "MERGED",
            "createdAt": "2026-04-05T00:00:00Z",
            "mergedAt": "2026-11-02T00:00:00Z",
            "closedAt": "2026-11-02T00:00:00Z",
            "isDraft": False,
        },
        {
            "number": 2,
            "title": "Brand new",
            "state": "OPEN",
            "createdAt": "2026-11-05T00:00:00Z",
            "mergedAt": None,
            "closedAt": None,
            "isDraft": True,
        },
    ]
    new = ex.refresh_change_map(old, live, "2026-11-10")
    by = {p["n"]: p for p in new["prs"]}
    assert by[1]["s"] == "MERGED" and by[1]["did"] == "what it did"
    assert by[2]["t"] == "Brand new" and "not been written" in by[2]["did"]
    assert new["as_of"] == "2026-11-10"


def test_a_system_card_names_the_system_and_marks_what_is_unplugged_and_what_is_waiting() -> None:
    data = ex.parse_system_page(_page())
    cards = mc.system_cards(data)
    assert len(cards) == 1
    c = cards[0]
    assert "The test-run door" in c.title
    assert "only runs if I remember" in c.text  # the manual command
    assert "nothing calls it" in c.text  # the uncalled module
    assert "835" in c.text  # the fix waiting
    assert "October 31" in c.text  # carries the map's date: never more confident than its age


def test_a_card_is_capped_so_one_big_system_cannot_eat_the_links_budget() -> None:
    data = ex.parse_system_page(_page())
    data["families"][0]["systems"][0]["members"] = [
        {
            "n": f"core/m{i}.py",
            "p": "word " * 40,
            "k": "module",
            "fx": [],
            "t": 1,
            "c": 1,
            "w": 0,
            "mode": "part",
        }
        for i in range(200)
    ]
    assert len(mc.system_cards(data)[0].text) <= mc.CARD_CHARS


def test_a_change_card_carries_number_status_title_and_what_it_did() -> None:
    d = {
        "as_of": "2026-11-10",
        "prs": [
            {
                "n": 742,
                "t": "Real clock",
                "s": "MERGED",
                "m": "2026-11-01",
                "is": "the clock",
                "did": "Puts the real time under his words.",
            }
        ],
    }
    c = mc.change_cards(d)[0]
    assert (
        "742" in c.text and "MERGED" in c.text and "Real clock" in c.text and "real time" in c.text
    )


def test_a_missing_map_file_is_loud_never_an_empty_map(tmp_path: Path) -> None:
    with pytest.raises(mc.MapUnreadable):
        mc.load_system(tmp_path / "nope.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    with pytest.raises(mc.MapUnreadable):
        mc.load_system(bad)
    empty = tmp_path / "empty.json"
    empty.write_text(json.dumps({"as_of": "x", "families": []}), encoding="utf-8")
    with pytest.raises(mc.MapUnreadable):
        mc.load_system(empty)


def test_the_standing_block_gives_the_age_the_piles_and_says_when_old() -> None:
    sysd = ex.parse_system_page(_page())
    chg = {
        "as_of": "2026-11-01",
        "prs": [
            {"n": 1, "t": "a", "s": "OPEN", "k": "new", "is": "", "did": ""},
            {"n": 2, "t": "b", "s": "MERGED", "k": "new", "is": "", "did": ""},
        ],
    }
    block = mc.standing_block(sysd, chg, today="2026-11-10")
    assert "THE SYSTEM I LIVE IN" in block
    assert "1 families" in block or "1 family" in block
    assert "1 command" in block  # manual commands pile
    assert "OPEN" in block or "open" in block
    assert "old" in block.lower()  # October map is stale on 2026-11-10


import numpy as np  # noqa: E402

from divineos.core import memory_linkage_retriever as mlr  # noqa: E402

_REAL_EMBED_TEXT_IMPL = mlr._embed_text_impl


def _bow(text: str):
    """A bag-of-words vector, so a topic and a card that share words are close and others are not."""
    v = np.zeros(256, dtype=np.float32)
    for w in "".join(c.lower() if c.isalnum() else " " for c in text).split():
        v[zlib.crc32(w.encode()) % 256] += (
            1.0  # not hash(): that is salted per process and made this flaky
        )
    n = float(np.linalg.norm(v))
    return v / n if n else v


@pytest.fixture()
def maps_lane(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    d = tmp_path / "maps"
    d.mkdir()
    (d / "system_map.json").write_text(json.dumps(ex.parse_system_page(_page())), encoding="utf-8")
    (d / "change_map.json").write_text(
        json.dumps(
            {
                "as_of": "2026-11-10",
                "prs": [
                    {
                        "n": 742,
                        "t": "Real clock under his words",
                        "s": "MERGED",
                        "m": "2026-11-01",
                        "is": "the clock",
                        "did": "Puts the real time under his words.",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setenv("DIVINEOS_MAPS_DIR", str(d))
    monkeypatch.setattr(mlr, "_embed_text_impl", _bow)
    monkeypatch.setattr(mlr, "_embed_topic", _bow)
    monkeypatch.setattr(mlr, "_EMBEDDING_CACHE", {})
    for name in (
        "_load_corrections",
        "_load_knowledge",
        "_load_wall",
        "_load_exploration",
        "_load_letters",
        "_load_worklist",
        "_load_moments",
    ):
        monkeypatch.setattr(mlr, name, lambda: [])
    mlr._LANE_STATE.update(missing=0, drawer_error=None, map_error=None)
    return d


def test_the_map_lane_loads_a_card_per_system_and_per_change(maps_lane: Path) -> None:
    items = mlr._load_maps()
    assert {i.source for i in items} == {"map"}
    assert len(items) == 2  # one system, one change


def test_a_topic_the_map_covers_brings_its_card(maps_lane: Path) -> None:
    got = mlr.retrieve_v1("which doors refuse a whole-house test run by hand, the test-run door")
    assert any(p.source == "map" and "test-run door" in p.title for p in got)


def test_the_map_lane_never_brings_more_than_one_card_so_it_cannot_crowd_out_his_words(
    maps_lane: Path,
) -> None:
    """Live use found this: on a real sentence four of the five slots were map cards."""
    (maps_lane / "change_map.json").write_text(
        json.dumps(
            {
                "as_of": "2026-11-10",
                "prs": [
                    {
                        "n": n,
                        "t": f"The test-run door change {n}",
                        "s": "MERGED",
                        "m": "2026-11-01",
                        "is": "door",
                        "did": "A test-run door refusing a whole-house test run by hand.",
                    }
                    for n in range(1, 8)
                ],
            }
        ),
        encoding="utf-8",
    )
    got = mlr.retrieve_v1("which doors refuse a whole-house test run by hand, the test-run door")
    assert len([p for p in got if p.source == "map"]) == 1


def test_an_unrelated_sentence_brings_no_map_card(maps_lane: Path) -> None:
    got = mlr.retrieve_v1("what should we cook for dinner on friday with the neighbours")
    assert not [p for p in got if p.source == "map"]


def test_an_unreadable_map_is_recorded_for_the_surface_not_read_as_empty(
    tmp_path: Path, maps_lane: Path
) -> None:
    (maps_lane / "system_map.json").write_text("{not json", encoding="utf-8")
    items = mlr._load_maps()
    assert mlr._LANE_STATE["map_error"]
    assert not [i for i in items if "test-run door" in i.title]


def test_warm_collects_the_map_cards_so_their_vectors_get_filled(
    maps_lane: Path, monkeypatch
) -> None:
    """Live use found this: warm() has its own list of loaders and the new lane was not on it, so
    'linkage warm' reported nothing to compute and the cards had no vectors."""
    from divineos.core import vector_drawer as vd

    seen: list[str] = []
    monkeypatch.setattr(
        mlr, "_embed_text_impl", _REAL_EMBED_TEXT_IMPL
    )  # collect mode lives inside the real one
    monkeypatch.setattr(
        vd,
        "fill",
        lambda texts, progress=None, encode_many=None: (
            seen.extend(texts) or {"asked": len(seen), "already": 0, "computed": 0}
        ),
    )
    mlr.warm()
    assert any("test-run door" in t for t in seen)
    assert any("Change Map #742" in t for t in seen)


def test_the_surface_turns_a_map_error_into_could_not_run() -> None:
    import inspect

    from divineos.core import memory_linkage as ml

    assert "map_error" in inspect.getsource(ml)


def test_the_briefing_block_reads_the_files_and_names_the_age(maps_lane: Path) -> None:
    block = mc.briefing_block(today="2026-11-20")
    assert "THE SYSTEM I LIVE IN" in block and "OLD" in block


def test_the_briefing_block_with_no_files_says_it_could_not_read_them(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("DIVINEOS_MAPS_DIR", str(tmp_path / "nothing"))
    block = mc.briefing_block(today="2026-11-10")
    assert "could not read" in block.lower() and "THE SYSTEM I LIVE IN" in block


def test_the_dashboard_panel_passes_the_voice_and_size_gates_for_both_a_good_and_a_missing_map(
    maps_lane: Path, tmp_path: Path, monkeypatch
) -> None:
    from divineos.core.multiplex_panels import Panel, Tier
    from divineos.core.multiplex_renderer import render_panel

    good = Panel("system_i_live_in", Tier.ALWAYS, mc.panel_block(today="2026-11-20"), "the maps")
    rendered, ok = render_panel(good)
    assert ok, rendered
    monkeypatch.setenv("DIVINEOS_MAPS_DIR", str(tmp_path / "nothing"))
    missing = Panel("system_i_live_in", Tier.ALWAYS, mc.panel_block(today="2026-11-20"), "the maps")
    rendered, ok = render_panel(missing)
    assert ok, rendered
    assert "could not read" in missing.content


def test_the_real_panel_is_in_the_dashboards_always_list() -> None:
    import inspect

    from divineos.core import multiplex_panels as mp

    assert "system_i_live_in" in inspect.getsource(mp._always_essential_panels)


def test_the_briefing_command_prints_the_block() -> None:
    import inspect

    from divineos.cli import knowledge_commands as kc

    assert "map_cards" in inspect.getsource(kc)


def test_the_standing_block_says_it_could_not_read_a_map_never_an_empty_block() -> None:
    block = mc.standing_block(None, None, today="2026-11-10")
    assert "could not read" in block.lower()
