"""Two seats must count the SAME commit or their numbers can never be compared (Aria 2026-12-19: 836 on main's tree
against 901 on one seat's checkout). The recount reads `origin/main` through a clean export, prints the commit it
counted, and lists what exists only in this seat's checkout as a separate line.
"""

import importlib.util
import subprocess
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


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        capture_output=True,
        text=True,
        check=True,
        encoding="utf-8",
    ).stdout.strip()


def _repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    (repo / "committed.py").write_text("x = 1\n", encoding="utf-8")
    (repo / "pkg").mkdir()
    (repo / "pkg" / "inner.py").write_text("y = 2\n", encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "one")
    return repo


def test_the_export_is_the_commit_not_the_checkout(tmp_path) -> None:
    repo = _repo(tmp_path)
    (repo / "uncommitted.py").write_text(
        "z = 3\n", encoding="utf-8"
    )  # in the checkout, not on main
    (repo / "committed.py").write_text("x = 999\n", encoding="utf-8")  # edited, not committed
    dest = tmp_path / "export"
    sha = rc.export_tree(repo, "main", dest)
    assert sha == _git(repo, "rev-parse", "main")
    assert (dest / "committed.py").read_text(encoding="utf-8") == "x = 1\n"
    assert (dest / "pkg" / "inner.py").exists()
    assert not (dest / "uncommitted.py").exists()


def test_an_unknown_ref_refuses_instead_of_counting_nothing(tmp_path) -> None:
    repo = _repo(tmp_path)
    try:
        rc.export_tree(repo, "no-such-ref", tmp_path / "export")
    except RuntimeError as exc:
        assert "no-such-ref" in str(exc)
    else:
        raise AssertionError("an unreadable ref must stop the recount, not produce an empty map")


def test_what_exists_only_in_one_checkout_is_listed_apart_and_sorted() -> None:
    here = ["core/a.py", "core/b.py", "core/z_new.py", "core/m_new.py"]
    on_main = ["core/a.py", "core/b.py", "core/gone_here.py"]
    assert rc.only_in_this_checkout(here, on_main) == ["core/m_new.py", "core/z_new.py"]


def test_the_counted_commit_is_written_into_the_map_when_given() -> None:
    old = {"as_of": "x", "limits": "", "findings": [], "families": []}
    house = rc.House(
        modules=[],
        src_texts={},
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
    counted = {
        "commit": "abc123",
        "ref": "origin/main",
        "seat": "aether",
        "only_in_this_checkout": ["core/x.py"],
    }
    new, _ = rc.recount(old, house, "2026-12-19", counted=counted)
    assert new["counted"] == counted
    plain, _ = rc.recount(old, house, "2026-12-19")
    assert "counted" not in plain
