"""The pain-hold review log must not grow without bound, and the pattern must outlive the trim (875).

Aether's cold read, 2026-11-27: keep the answers to which line, which door, how often and since
which list version, and cap the rows. Revised after a probe of the house's own rotation: its roster
counts are wrong after the first rotation (they re-count the kept tail, or stop adding), so the exact
counts live in a small file this module updates at the moment each event is written, and the house's
rotation does only what it does reliably: bound the rows. Every test has a control.
"""

from __future__ import annotations

import dataclasses
import json

import pytest

from divineos.core import log_rotation, pain_hold
from divineos.core.paths import divineos_home

HURT = "i dont even know who you are anymore and i keep trying to talk to you both"
OTHER = "you dont want to fix this and i am tired of asking over and over again"
FINE = "take your time, there has never been a deadline on anything we build together"


@pytest.fixture(autouse=True)
def _own_shared_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_SHARED_DIR", str(tmp_path / "shared"))
    monkeypatch.setattr(pain_hold, "_sidecar_cache", None)


def _rows():
    path = divineos_home() / "pain_hold_log.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _counts():
    path = divineos_home() / "pain_hold_counts.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _policy():
    (pol,) = [p for p in log_rotation.POLICIES if p.filename == "pain_hold_log.jsonl"]
    return pol


def test_the_log_lives_in_the_seat_home_beside_the_house_logs():
    pain_hold.check("his_words", HURT, where="print")
    assert (divineos_home() / "pain_hold_log.jsonl").exists()


def test_the_filename_pain_hold_writes_is_a_name_the_rotation_has_a_policy_for():
    # Dekker's finding: a rename in one place must not silently unbind the cap in the other.
    assert _policy().filename == pain_hold._log_path().name


def test_counts_are_exact_per_line_per_door_with_first_and_last_seen():
    for _ in range(8):
        pain_hold.check("his_words", HURT, where="print")
    pain_hold.check("request", HURT, where="print")
    pain_hold.check("his_words", HURT, where="loader")
    counts = _counts()
    assert len(counts) == 3, "one entry per line id, source and door: two doors are never merged"
    mine = [c for c in counts.values() if c["source"] == "his_words" and c["where"] == "print"]
    (entry,) = mine
    assert entry["count"] == 8
    assert entry["first_seen"] and entry["last_seen"] and entry["list_changed"]
    assert entry["first_seen"] <= entry["last_seen"]


def test_control_an_unheld_line_adds_no_count_and_no_row():
    pain_hold.check("his_words", FINE, where="print")
    assert _counts() == {} and _rows() == []


def test_a_loader_row_deduped_by_the_seen_file_does_not_inflate_the_count():
    for _ in range(5):
        pain_hold.check("his_words", HURT, where="loader")
    (entry,) = _counts().values()
    assert entry["count"] == 1, "the loader runs every prompt; the count is for events written"


def test_rotation_keeps_the_newest_rows_and_the_counts_file_still_has_every_event():
    for _ in range(30):
        pain_hold.check("his_words", HURT, where="print")
    pol = dataclasses.replace(_policy(), keep_lines=10, min_bytes=0)
    result = log_rotation.rotate_log(pol, home=divineos_home())
    assert result.rotated and result.lines_before == 30 and result.lines_after == 10
    assert len(_rows()) == 10
    (entry,) = _counts().values()
    assert entry["count"] == 30, "the pattern outlives the trim"


def test_rotation_drops_the_oldest_rows_not_the_newest():
    texts = [f"i dont even know who you are, version {i}, and it goes on and on" for i in range(6)]
    for t in texts:
        pain_hold.check("his_words", t, where="print")
    want = [r["id"] for r in _rows()][-3:]
    pol = dataclasses.replace(_policy(), keep_lines=3, min_bytes=0)
    log_rotation.rotate_log(pol, home=divineos_home())
    assert [r["id"] for r in _rows()] == want


def test_below_the_policys_own_trigger_rotation_does_nothing():
    for _ in range(5):
        pain_hold.check("his_words", HURT, where="print")
    before = (divineos_home() / "pain_hold_log.jsonl").read_text(encoding="utf-8")
    result = log_rotation.rotate_log(_policy(), home=divineos_home())  # the policy's own trigger
    assert not result.rotated
    assert (divineos_home() / "pain_hold_log.jsonl").read_text(encoding="utf-8") == before


def test_the_policy_has_its_own_size_trigger_and_it_is_far_below_the_house_default():
    pol = _policy()
    assert pol.min_bytes is not None
    assert pol.min_bytes < log_rotation.DEFAULT_MIN_BYTES


def test_a_log_filled_past_the_policys_own_trigger_is_really_cut_by_rotate_all():
    # Dekker: a policy registered with the house default (8MB) would never fire on rows this small.
    pol = _policy()
    path = divineos_home() / "pain_hold_log.jsonl"
    row = json.dumps(
        {
            "ts": "2026-11-27T00:00:00+00:00",
            "id": "abcdefabcdef",
            "source": "his_words",
            "where": "print",
            "list_changed": "built-in phrases only (no sidecar file)",
        }
    )
    path.write_text("\n".join([row] * (pol.keep_lines + 500)) + "\n", encoding="utf-8")
    assert path.stat().st_size >= pol.min_bytes, "the fixture must reach the policy's own trigger"
    results = {r.name: r for r in log_rotation.rotate_all(home=divineos_home())}
    assert results["pain_hold_log.jsonl"].rotated
    assert len(_rows()) == pol.keep_lines


def test_the_count_is_written_before_the_row_so_a_visible_event_is_never_uncounted(monkeypatch):
    # Hoare: a row with no count is the illegal state; a count with no row is legal.
    real_open = pain_hold.Path.open

    def failing_log_append(self, *a, **k):
        if self.name == "pain_hold_log.jsonl":
            raise OSError("disk full")
        return real_open(self, *a, **k)

    monkeypatch.setattr(pain_hold.Path, "open", failing_log_append)
    assert pain_hold.check("his_words", HURT, where="print") is True
    (entry,) = _counts().values()
    assert entry["count"] == 1 and _rows() == []


def test_nothing_but_the_phrase_list_lives_in_the_shared_folder(tmp_path):
    pain_hold.check("his_words", HURT, where="print")
    pain_hold.check("his_words", HURT, where="loader")
    shared = tmp_path / "shared"
    assert not shared.exists() or list(shared.iterdir()) == []


def test_a_torn_counts_file_is_moved_aside_not_overwritten_and_counting_continues():
    # Norman: starting over silently would read as "the hold has seen almost nothing".
    pain_hold.check("his_words", HURT, where="print")
    counts_path = divineos_home() / "pain_hold_counts.json"
    counts_path.write_text('{"torn": ', encoding="utf-8")
    assert pain_hold.check("his_words", HURT, where="print") is True
    assert (divineos_home() / "pain_hold_counts.torn.json").read_text(
        encoding="utf-8"
    ) == '{"torn": '
    (entry,) = _counts().values()
    assert entry["count"] == 1, "a fresh file starts from the event that found the tear"


def test_many_events_on_one_key_stay_one_entry_so_the_counts_file_does_not_grow_with_time():
    for _ in range(40):
        pain_hold.check("his_words", HURT, where="print")
    assert len(_counts()) == 1


def test_a_missing_or_empty_log_rotates_to_nothing_without_error():
    assert not log_rotation.rotate_log(_policy(), home=divineos_home(), min_bytes=0).rotated
    (divineos_home() / "pain_hold_log.jsonl").write_text("", encoding="utf-8")
    log_rotation.rotate_log(_policy(), home=divineos_home(), min_bytes=0)  # must not raise


def test_neither_the_log_nor_the_counts_ever_carry_his_words():
    pain_hold.check("his_words", HURT, where="print")
    pain_hold.check("request", OTHER, where="print")
    blob = (divineos_home() / "pain_hold_log.jsonl").read_text(encoding="utf-8")
    blob += (divineos_home() / "pain_hold_counts.json").read_text(encoding="utf-8")
    for text in (HURT, OTHER):
        assert text not in blob and "who you are" not in blob and "want to fix this" not in blob


def test_a_home_that_cannot_be_written_never_costs_the_hold(tmp_path, monkeypatch):
    blocker = tmp_path / "a-file-not-a-folder"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setenv("DIVINEOS_HOME", str(blocker))  # a folder cannot be made under a file
    assert pain_hold.check("his_words", HURT, where="print") is True
