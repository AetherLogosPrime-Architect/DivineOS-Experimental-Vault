"""The dedup wrapper is retired and nothing runs it.

Its only wrapped child, the ear surface, was retired 2026-11-18, and the repeat-collapse for every
prompt surface lives in the router (core/hook_router.py through core/context_dedup.py, classified
in COLLAPSE_POLICY and pinned by test_hook_router). Walk walk-41ae0aa4d0c6, draft
retire_the_dedup_wrapper_draft_2026-11-18.md.

Pinned here: the script is archived and not in the live hooks, no live registration names it, and
the contract test's list of sites it cannot scan no longer carries it. The context_dedup machinery
and the scanner tests for wrapped commands (which use made-up commands) stay.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / ".claude" / "hooks" / "dedup-wrap.sh"
ARCHIVED = ROOT / "docs" / "archives" / "retired_hooks" / "dedup-wrap.sh"


def test_the_script_is_archived_and_not_in_the_live_hooks() -> None:
    assert not LIVE.exists()
    assert ARCHIVED.exists()


def test_no_live_registration_names_it() -> None:
    for rel in (".claude/settings.json", ".claude/hooks/dads_table_children.json"):
        assert "dedup-wrap.sh" not in (ROOT / rel).read_text(encoding="utf-8"), rel


def test_the_contract_test_no_longer_lists_it_as_an_unscannable_site() -> None:
    text = (ROOT / "tests" / "test_hook_dedup_contract.py").read_text(encoding="utf-8")
    start = text.index("_UNRESOLVED_KEY_SITES = {")
    block = text[start : text.index("\n}\n", start)]
    assert '"dedup-wrap.sh"' not in block


def test_the_router_still_collapses_repeats_through_the_dedup_module() -> None:
    # What replaced the wrapper must still exist, or retiring it would have removed the job.
    assert (ROOT / "src" / "divineos" / "core" / "context_dedup.py").exists()
    router = (ROOT / "src" / "divineos" / "core" / "hook_router.py").read_text(encoding="utf-8")
    assert "COLLAPSE_POLICY" in router
