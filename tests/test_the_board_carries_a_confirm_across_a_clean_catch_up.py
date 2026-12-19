"""The board must not read a clean catch-up as a changed fix.

Dad 2026-12-19: moving main must not send every waiting fix back to the auditor. The merge
gate has had a rung for this since June (`validate_external_ai_confirm`: same patch-id after a
catch-up is the same reviewed change). The board never asked it: `classify` compared only the
commit hash, so a clean merge of main into a branch (new head, same change) read CHANGED and
told us to ask her again. Aether found the split 2026-12-19: two instruments, one fact, and the
one the family reads had no memory of the rung.

The rule, kept honest by its controls: a confirm at an older head carries to the live head only
when the branch's own change is provably the same. A changed diff, a conflict resolved by hand
(which changes the diff), an old head that cannot be found, or a patch-id that cannot be computed
all read CHANGED. Could not tell is never a pass.
"""

from __future__ import annotations

import subprocess
from datetime import date
from pathlib import Path

import pytest

from divineos.core.landing_status import (
    CHANGED,
    CONFIRMED,
    READY,
    classify,
    git_carrier,
    same_change,
)

OLD = "aaaaaaa1111111"
LIVE = "bbbbbbb2222222"
TODAY = date(2026, 12, 19)


def _classify(carried, held=()):
    return classify(
        pr=915,
        branch="fix",
        head_sha=LIVE,
        confirms={915: [OLD]},
        told_dates={},
        held_stations=held,
        today=TODAY,
        carried=carried,
    )


def test_an_older_confirm_whose_change_is_the_same_reads_ready():
    status = _classify(lambda old, head: True)
    assert status.label == READY
    assert "catch-up" in status.detail and "same change" in status.detail


def test_an_older_confirm_whose_change_moved_still_reads_changed():
    status = _classify(lambda old, head: False)
    assert status.label == CHANGED


def test_with_no_way_to_compare_the_old_rule_stands():
    assert _classify(None).label == CHANGED


def test_a_carried_confirm_is_still_held_by_what_else_is_held():
    status = _classify(lambda old, head: True, held=("8-audit",))
    assert status.label == CONFIRMED and "8-audit" in status.detail


def test_the_carrier_is_asked_about_the_old_and_the_live_head():
    asked = []
    _classify(lambda old, head: asked.append((old, head)) or False)
    assert asked == [(OLD, LIVE)]


def test_same_change_needs_both_ids_and_they_must_match():
    ids = {"old-full": "p1", "live": "p1"}
    resolve = {OLD: "old-full"}.get
    assert same_change(OLD, "live", resolve=resolve, patch_id_of=ids.get) is True
    assert same_change(OLD, "live", resolve=resolve, patch_id_of={"old-full": "p1"}.get) is False
    assert same_change(OLD, "live", resolve=lambda _s: None, patch_id_of=ids.get) is False
    assert same_change(OLD, "live", resolve=resolve, patch_id_of=lambda _s: None) is False
    differ = {"old-full": "p1", "live": "p2"}
    assert same_change(OLD, "live", resolve=resolve, patch_id_of=differ.get) is False


def _with_a_hold(hold_day, confirm_day, carried=lambda old, head: True):
    return classify(
        pr=915,
        branch="fix",
        head_sha=LIVE,
        confirms={915: [OLD]},
        told_dates={},
        held_stations=(),
        today=TODAY,
        her_hold=(hold_day, "ccccccc3333333", "the reason"),
        confirm_days={915: [(confirm_day, OLD)]},
        carried=carried,
    )


def test_a_hold_of_hers_that_is_not_provably_older_stops_the_carry():
    """Aether's cold read, 2026-12-19, limit 1: she confirmed, then held a later head, then the
    author came back to the confirmed change. A carry that never looks at the hold would read her
    refusal past. The older hold is fine; one that is newer, the same day, or undated is not."""
    older, newer = date(2026, 12, 10), date(2026, 12, 12)
    assert _with_a_hold(older, newer).label == READY
    assert _with_a_hold(newer, older).label == CHANGED
    assert _with_a_hold(newer, newer).label == CHANGED
    assert _with_a_hold(None, newer).label == CHANGED
    assert _with_a_hold(older, None).label == CHANGED


def test_a_hold_with_no_dates_to_order_it_by_stops_the_carry():
    status = classify(
        pr=915,
        branch="fix",
        head_sha=LIVE,
        confirms={915: [OLD]},
        told_dates={},
        held_stations=(),
        today=TODAY,
        her_hold=(date(2026, 12, 10), "ccccccc3333333", "the reason"),
        carried=lambda old, head: True,
    )
    assert status.label == CHANGED


def test_a_carrier_that_could_not_fetch_says_so_on_the_row():
    """Limit 2: a failed fetch compares two heads against different floors, so they differ and the
    row reads CHANGED. Without a word it looks like a changed fix; with one it reads as a stale clone."""

    def carried(old, head):
        return False

    carried.fetch_failed = True  # type: ignore[attr-defined]
    status = _classify(carried)
    assert status.label == CHANGED and "could not fetch" in status.detail


def test_the_real_carrier_records_that_a_fetch_failed(monkeypatch):
    from divineos.core import landing_status as ls

    monkeypatch.setattr(ls, "_git_ok", lambda args: False)
    monkeypatch.setattr(ls, "_git_out", lambda args: "")
    carried = git_carrier()
    assert getattr(carried, "fetch_failed", None) is False
    carried("short", LIVE)
    assert carried.fetch_failed is True  # type: ignore[attr-defined]


def test_building_the_carrier_touches_nothing_until_it_is_asked(monkeypatch):
    """Walk finding (Breaker, 2026-12-19): the briefing builds one on every start. A fetch at
    build time put the network in front of every briefing even when no confirm was stale."""
    from divineos.core import landing_status as ls

    calls: list[list[str]] = []
    monkeypatch.setattr(ls, "_git_out", lambda args: calls.append(args) or "")
    monkeypatch.setattr(ls, "_git_ok", lambda args: calls.append(args) or True)
    carried = git_carrier()
    assert calls == []
    assert carried("short", LIVE) is False
    assert any(c[:3] == ["fetch", "-q", "origin"] for c in calls)


def test_main_is_fetched_once_however_many_confirms_are_asked_about(monkeypatch):
    from divineos.core import landing_status as ls

    calls: list[list[str]] = []
    monkeypatch.setattr(ls, "_git_out", lambda args: calls.append(args) or "")
    monkeypatch.setattr(ls, "_git_ok", lambda args: calls.append(args) or True)
    carried = git_carrier()
    carried("short", LIVE)
    carried("short", LIVE)
    assert sum(1 for c in calls if c == ["fetch", "-q", "origin", "main"]) == 1


# --- the real thing, in a real repository: the controls that keep the rule honest -------------


def _git(repo: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return done.stdout.strip()


def _write(repo: Path, name: str, text: str) -> None:
    (repo / name).write_text(text, encoding="utf-8")


@pytest.fixture
def repo(tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q", "-b", "main")
    _write(tmp_path, "a.txt", "".join(f"line {i}\n" for i in range(1, 21)))
    _write(tmp_path, "b.txt", "b\n")
    _write(tmp_path, "c.txt", "x=1\n")
    _git(tmp_path, "add", ".")
    _git(tmp_path, "commit", "-q", "-m", "base")
    monkeypatch.chdir(tmp_path)
    return tmp_path


def _branch_with_a_change(repo: Path) -> str:
    _git(repo, "checkout", "-q", "-b", "fix")
    _write(repo, "a.txt", "".join(f"line {i}\n" for i in range(1, 21)).replace("line 5", "FIXED 5"))
    _git(repo, "commit", "-q", "-am", "the fix")
    return _git(repo, "rev-parse", "HEAD")


def _carried(repo: Path, old: str) -> bool:
    live = _git(repo, "rev-parse", "fix")
    return git_carrier(main_ref="main", fetch=False)(old[:9], live)


def test_a_clean_catch_up_carries_the_confirm(repo):
    old = _branch_with_a_change(repo)
    _git(repo, "checkout", "-q", "main")
    _write(repo, "b.txt", "b changed on main\n")
    _git(repo, "commit", "-q", "-am", "main moves elsewhere")
    _git(repo, "checkout", "-q", "fix")
    _git(repo, "merge", "-q", "--no-edit", "main")
    assert _git(repo, "rev-parse", "HEAD") != old
    assert _carried(repo, old) is True


def test_a_branch_whose_own_change_moved_does_not_carry(repo):
    old = _branch_with_a_change(repo)
    _write(repo, "a.txt", "".join(f"line {i}\n" for i in range(1, 21)).replace("line 9", "NEW 9"))
    _git(repo, "commit", "-q", "-am", "one more edit after she looked")
    assert _carried(repo, old) is False


def test_a_conflict_resolved_by_hand_does_not_carry(repo):
    _git(repo, "checkout", "-q", "-b", "fix")
    _write(repo, "c.txt", "x=2\n")
    _git(repo, "commit", "-q", "-am", "fix sets x to 2")
    old = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", "main")
    _write(repo, "c.txt", "x=3\n")
    _git(repo, "commit", "-q", "-am", "main sets x to 3")
    _git(repo, "checkout", "-q", "fix")
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", "merge", "main"],
        capture_output=True,
        text=True,
        check=False,
    )
    _write(repo, "c.txt", "x=4\n")
    _git(repo, "add", "c.txt")
    _git(repo, "commit", "-q", "--no-edit")
    assert _carried(repo, old) is False


def test_an_old_head_that_is_not_in_the_repository_does_not_carry(repo):
    _branch_with_a_change(repo)
    live = _git(repo, "rev-parse", "fix")
    assert git_carrier(main_ref="main", fetch=False)("deadbeef0", live) is False


def test_a_prefix_too_short_to_name_one_commit_does_not_carry(repo):
    old = _branch_with_a_change(repo)
    live = _git(repo, "rev-parse", "fix")
    assert git_carrier(main_ref="main", fetch=False)(old[:3], live) is False
