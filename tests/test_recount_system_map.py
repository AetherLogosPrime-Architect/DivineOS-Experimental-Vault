"""Dad 2026-11-10: "a note saying its outdated is not the same as updating it". The System Map's numbers
were last counted October 28 by scripts nobody has. This recounts every number from the real house and
says what it could not recount. Tests run on a small fixture house, so each rule is checked on purpose."""

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "recount_system_map", ROOT / "scripts" / "recount_system_map.py"
)
assert _spec and _spec.loader
rc = importlib.util.module_from_spec(_spec)
sys.modules["recount_system_map"] = rc  # a dataclass in the script looks its own module up here
_spec.loader.exec_module(rc)


def _house(**over) -> "rc.House":
    base = dict(
        modules=["core/ledger.py", "core/lonely.py", "core/new_thing.py"],
        src_texts={
            "core/ledger.py": "def append(): ...",
            "core/lonely.py": "x = 1",
            "core/caller.py": "from divineos.core import ledger\nledger.append()",
            "core/new_thing.py": "y = 2",
        },
        test_texts={
            "test_ledger.py": "from divineos.core.ledger import append",
            "test_ledger_more.py": "import divineos.core.ledger",
            "test_other.py": "nothing here",
        },
        runner_texts={
            ".claude/hooks/a.sh": "python -c 'from divineos.core import ledger'",
            ".claude/hooks/b.sh": "echo hi",
        },
        last_changed={"core/ledger.py": "2026-11-09"},
        open_pr_touches={"src/divineos/core/ledger.py": [835, 840]},
        hook_files=["a.sh", "b.sh", "c.py", "d.py"],
        hook_events={"a.sh": ["Stop"], "c.py": ["UserPromptSubmit"]},
        router_children={"d.py"},
        hook_start_counts={"a.sh": 12},
        own_logs={"c.py": 7},
        commands=["divineos learn", "divineos ask", "divineos obscure thing"],
        fires_texts={".claude/hooks/a.sh": "divineos learn 'x'"},
        message_texts={"src/divineos/cli/x.py": "run `divineos ask` to search"},
    )
    base.update(over)
    return rc.House(**base)


OLD_MODULE = {
    "n": "core/ledger.py",
    "p": "The permanent record.",
    "k": "module",
    "fx": [],
    "d": "2026-10-22",
    "t": 234,
    "c": 95,
    "w": 45,
    "mode": "part",
}


def test_a_module_is_recounted_from_the_house_and_keeps_its_plain_description() -> None:
    m = rc.recount_module(OLD_MODULE, _house())
    assert m["p"] == "The permanent record."  # the helpers' words are kept
    assert m["t"] == 2  # two test files name it, in either import form
    assert m["c"] == 1  # one other source file imports it (not itself)
    assert m["w"] == 1  # one hook script names it
    assert m["d"] == "2026-11-09"
    assert m["fx"] == [835, 840]


def test_a_relative_import_inside_a_package_counts_as_a_caller() -> None:
    """The first real recount said 89 modules were uncalled; a sample showed a package's modules were
    imported by their siblings with relative imports, which the rule had not read."""
    h = _house(
        modules=["clarity_system/base.py", "clarity_system/a.py", "core/ledger.py"],
        src_texts={
            "clarity_system/base.py": "class B: ...",
            "clarity_system/a.py": "from .base import B\nfrom . import base",
            "clarity_system/__init__.py": "from .base import B",
            "core/ledger.py": "x",
        },
    )
    m = rc.recount_module(
        {
            "n": "clarity_system/base.py",
            "p": "x",
            "k": "module",
            "fx": [],
            "d": "",
            "t": 0,
            "c": 0,
            "w": 0,
            "mode": "part",
        },
        h,
    )
    assert m["c"] == 2


def test_a_hook_that_runs_a_module_by_its_file_name_counts_as_wiring_it() -> None:
    h = _house(
        runner_texts={".claude/hooks/x.sh": 'python "$ROOT/src/divineos/core/lonely.py" "$ROOT"'}
    )
    m = rc.recount_module(
        {
            "n": "core/lonely.py",
            "p": "x",
            "k": "module",
            "fx": [],
            "d": "",
            "t": 0,
            "c": 0,
            "w": 0,
            "mode": "part",
        },
        h,
    )
    assert m["w"] == 1


def test_the_page_is_rendered_by_replacing_only_its_data_and_keeping_the_rest() -> None:
    page = (
        '<html><script>\nconst DATA = {"limits": "old", "window": "w", "ci": "x", "ci_date": "d"};\n'
        'const FAMS = [{"old": 1}];\nconst FINDINGS = [{"title": "old"}];\nconst ASOF = "October 31, 2026";\n'
        "function render(){ return 'untouched code'; }\n</script></html>"
    )
    new = {
        "as_of": "2026-11-10",
        "limits": "fresh limits",
        "families": [{"key": "k"}],
        "findings": [{"title": "fresh"}],
        "window": "since 2026-10-27",
    }
    out = rc.render_page(page, new, ci="success", ci_date="2026-11-10")
    assert (
        '"fresh limits"' in out and '"since 2026-10-27"' in out and '"ci_date": "2026-11-10"' in out
    )
    assert 'const FAMS = [{"key": "k"}];' in out
    assert 'const ASOF = "2026-11-10";' in out
    assert "untouched code" in out  # the page's own code is not touched
    assert '"old"' not in out


def test_rendering_a_page_without_the_data_refuses_instead_of_publishing_nothing() -> None:
    import pytest

    with pytest.raises(ValueError):
        rc.render_page(
            "<html>no data</html>",
            {"as_of": "x", "limits": "", "families": [], "findings": [], "window": ""},
            ci="success",
            ci_date="d",
        )


def test_a_module_nothing_names_reads_zero_not_the_old_number() -> None:
    old = dict(OLD_MODULE, n="core/lonely.py", t=9, c=9, w=9)
    m = rc.recount_module(old, _house())
    assert (m["t"], m["c"], m["w"]) == (0, 0, 0)


def test_a_hook_registered_in_settings_is_automatic_with_its_events() -> None:
    m = rc.recount_hook(
        {"n": "a.sh", "p": "x", "k": "hook", "mode": "helper", "e": [], "f": None}, _house()
    )
    assert m["mode"] == "auto" and m["e"] == ["Stop"] and m["f"] == 12


def test_a_hook_run_by_the_router_is_automatic_not_a_helper() -> None:
    """The old dark-matter check called hooks dead that a router runs; an accuser is checked too."""
    m = rc.recount_hook(
        {"n": "d.py", "p": "x", "k": "hook", "mode": "helper", "e": [], "f": None}, _house()
    )
    assert m["mode"] == "auto"


def test_a_hook_reached_by_nothing_is_a_helper() -> None:
    m = rc.recount_hook(
        {"n": "b.sh", "p": "x", "k": "hook", "mode": "auto", "e": ["Stop"], "f": 5}, _house()
    )
    assert m["mode"] == "helper" and m["e"] == []


def test_no_firing_record_is_not_the_same_as_recorded_zero() -> None:
    h = _house(hook_start_counts={"a.sh": 0})
    zero = rc.recount_hook({"n": "a.sh", "p": "x", "k": "hook"}, h)
    none = rc.recount_hook({"n": "c.py", "p": "x", "k": "hook"}, _house(own_logs={}))
    assert zero["f"] == 0  # recorded: it ran zero times in the log
    assert none["f"] is None  # no record: the log cannot see this kind of hook


def test_a_hook_with_its_own_log_shows_that_count_and_says_where_it_came_from() -> None:
    m = rc.recount_hook({"n": "c.py", "p": "x", "k": "hook"}, _house())
    assert m["f"] == 7 and m.get("f_from") == "its own log"


def test_commands_are_sorted_by_how_they_reach_me() -> None:
    parts = {p["n"]: p for p in rc.command_parts(_house())}
    assert parts["divineos learn"]["mode"] == "auto"  # a hook names it
    assert parts["divineos ask"]["mode"] == "text"  # only a message names it
    assert parts["divineos obscure thing"]["mode"] == "manual"  # nothing names it


def test_a_longer_command_name_is_not_credited_to_its_prefix() -> None:
    h = _house(
        commands=["divineos learn", "divineos learn more"],
        fires_texts={"a.sh": "divineos learn more now"},
        message_texts={},
    )
    parts = {p["n"]: p for p in rc.command_parts(h)}
    assert parts["divineos learn more"]["mode"] == "auto"
    assert parts["divineos learn"]["mode"] == "manual"


def test_a_part_the_old_map_never_had_goes_in_a_room_for_new_parts_and_says_so() -> None:
    old = {
        "as_of": "x",
        "families": [
            {
                "key": "m",
                "title": "Memory",
                "blurb": "b",
                "systems": [{"name": "s", "what": "w", "why": "y", "members": [dict(OLD_MODULE)]}],
            }
        ],
        "findings": [],
        "limits": "",
    }
    new, report = rc.recount(old, _house(), today="2026-11-10")
    keys = [f["key"] for f in new["families"]]
    assert "added" in keys
    added = [
        m["n"]
        for f in new["families"]
        if f["key"] == "added"
        for sy in f["systems"]
        for m in sy["members"]
    ]
    assert "core/new_thing.py" in added
    assert "core/new_thing.py" in report["added"]


def test_a_part_that_is_gone_is_listed_not_silently_dropped() -> None:
    gone = dict(OLD_MODULE, n="core/deleted.py")
    old = {
        "as_of": "x",
        "families": [
            {
                "key": "m",
                "title": "Memory",
                "blurb": "b",
                "systems": [
                    {"name": "s", "what": "w", "why": "y", "members": [dict(OLD_MODULE), gone]}
                ],
            }
        ],
        "findings": [],
        "limits": "",
    }
    new, report = rc.recount(old, _house(), today="2026-11-10")
    assert report["gone"] == ["core/deleted.py"]
    all_names = [m["n"] for f in new["families"] for sy in f["systems"] for m in sy["members"]]
    assert "core/deleted.py" not in all_names


def test_the_map_is_dated_today_and_says_what_it_could_not_recount() -> None:
    old = {
        "as_of": "October 31, 2026",
        "families": [
            {
                "key": "m",
                "title": "Memory",
                "blurb": "b",
                "systems": [{"name": "s", "what": "w", "why": "y", "members": [dict(OLD_MODULE)]}],
            }
        ],
        "findings": [],
        "limits": "old",
    }
    new, report = rc.recount(old, _house(), today="2026-11-10")
    assert "2026-11-10" in new["as_of"]
    assert "works" in new["limits"].lower()  # still says no part is proven to work by this
    assert isinstance(report["not_recounted"], list)


def test_the_findings_are_rewritten_from_the_new_numbers() -> None:
    old = {
        "as_of": "x",
        "families": [
            {
                "key": "m",
                "title": "Memory",
                "blurb": "b",
                "systems": [{"name": "s", "what": "w", "why": "y", "members": [dict(OLD_MODULE)]}],
            }
        ],
        "findings": [{"title": "stale", "tone": "red", "text": "old"}],
        "limits": "",
    }
    new, _ = rc.recount(old, _house(), today="2026-11-10")
    texts = " ".join(f["title"] + f["text"] for f in new["findings"])
    assert "stale" not in texts
    assert "commands" in texts.lower()


def test_an_old_map_is_never_replaced_without_a_copy_of_the_file_replaced(tmp_path) -> None:
    """2026-12-12 and 2026-12-19: the script said the old data was kept while the file it replaced had no copy.
    The copy is of the CURRENT file, made before the write (tests/test_the_map_is_written_per_seat.py pins it
    in full; this one pins that a stale date inside the map no longer matters, because the name is the time)."""
    import datetime
    import json

    path = tmp_path / "system_map.aether.json"
    path.write_text(
        json.dumps({"as_of": "October 31 2026 afternoon", "marker": "first"}), encoding="utf-8"
    )
    one = rc.write_seat_map(
        tmp_path,
        "aether",
        {"as_of": "October 31 2026 afternoon", "marker": "second"},
        {},
        datetime.datetime(2026, 12, 12, 2, 21, 0),
    )
    two = rc.write_seat_map(
        tmp_path,
        "aether",
        {"as_of": "October 31 2026 afternoon", "marker": "third"},
        {},
        datetime.datetime(2026, 12, 12, 2, 21, 5),
    )
    assert one != two
    assert json.loads(one.read_text(encoding="utf-8"))["marker"] == "first"
    assert json.loads(two.read_text(encoding="utf-8"))["marker"] == "second"
