"""A walk finding is refused unless the lens's delivered file was opened with the Read tool AND the finding carries
that delivery's receipt (docs/drafts/a_finding_cannot_land_until_its_lens_was_opened_with_the_read_tool_draft_2026-11-20.md,
walk-a8515f2d65cd).

Dad, 2026-11-20: "from now on" is a promise with no backing; what the walk requires of me must change in the structure.
Measured that morning: findings written about twenty seconds after delivery, the lens text never in context.
The Read record is the read gate's own per-session file; these tests write real files there, no mocks.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from divineos.core import council_walk as cw
from divineos.core import read_gate
from divineos.core.council.engine import get_council_engine
from divineos.core.council.lens_text import lens_plain

PROBLEM = "Whether a finding can be written from memory when the lens file was never opened"
FINDING = "a real finding of sufficient length to be stored against this lens"


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(cw, "divineos_home", lambda: tmp_path)
    monkeypatch.setattr(read_gate, "STATE_DIR", tmp_path)
    yield


def _opened(*paths: Path, extent: str = "whole") -> None:
    """Write the read gate's per-session record the way the hook does: (tool, target) pairs and each read's extent."""
    seen = tmp_state() / "read_gate_seen.json"
    seen.write_text(
        json.dumps(
            {
                "transcript": "t",
                "reads": sorted(["Read", str(p)] for p in paths),
                "extents": {str(p): extent for p in paths},
            }
        ),
        encoding="utf-8",
    )


def tmp_state() -> Path:
    return read_gate.STATE_DIR


def _receipt_in(path: Path, lens: str) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith(f"RECEIPT for {lens}:"):
            return line.split(":", 1)[1].strip()
    raise AssertionError(f"no receipt line for {lens} in {path}")


def _delivered(w, lens) -> tuple[Path, str]:
    cw.deliver_lens(lens, w["walk_id"])
    path = cw.lens_file(w["walk_id"], lens)
    return path, _receipt_in(path, lens)


def test_the_first_apply_is_refused_names_the_file_and_carries_neither_text_nor_receipt():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    with pytest.raises(cw.WalkRefused) as refused:
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1)
    text = str(refused.value)
    path = cw.lens_file(w["walk_id"], lens)
    assert path.exists() and str(path) in text and "Read tool" in text
    wisdom = get_council_engine().get_expert(lens)
    assert lens_plain(wisdom) not in text, "the text arrives only by opening the file"
    assert _receipt_in(path, lens) not in text, "the receipt must not travel in the refusal"
    assert lens_plain(wisdom) in path.read_text(encoding="utf-8")


def test_delivered_but_never_opened_is_refused_and_says_to_read_the_file():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    with pytest.raises(cw.WalkRefused) as refused:
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)
    assert "Read tool" in str(refused.value) and str(path) in str(refused.value)


def test_opened_but_no_receipt_or_a_wrong_receipt_is_refused():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    _opened(path)
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1)
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt="not-the-token")


def test_opened_with_the_right_receipt_is_accepted_and_the_record_keeps_the_question():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    _opened(path)
    cw.apply_lens(w["walk_id"], lens, FINDING, question=2, receipt=token)
    row = next(r for r in cw.status(w["walk_id"])["lenses"] if r["lens"] == lens)
    assert row["state"] == "APPLIED" and "[answers Q2:" in row["content"]


def test_the_combined_delivery_file_also_counts_as_opened():
    w = cw.open_walk(PROBLEM)
    delivered = cw.deliver_open_lenses(w["walk_id"])
    combined = cw.write_delivery_copy(w["walk_id"], delivered)
    lens = delivered[0][0]
    token = _receipt_in(combined, lens)
    _opened(combined)
    cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_receipt_for_one_lens_does_not_cover_another():
    w = cw.open_walk(PROBLEM)
    first, second = w["lenses"][0], w["lenses"][1]
    p1, t1 = _delivered(w, first)
    p2, _t2 = _delivered(w, second)
    _opened(p1, p2)
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], second, FINDING, question=1, receipt=t1)


def test_a_fresh_delivery_retires_the_old_receipt():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, old = _delivered(w, lens)
    _opened(path)
    path, new = _delivered(w, lens)
    assert new != old
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=old)
    cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=new)


def test_a_one_line_read_does_not_clear_even_with_the_right_receipt():
    """Found by the live walk: a one-line Read plus a shell grep for the receipt passed both proofs without reading."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    _opened(path, extent="partial")
    with pytest.raises(cw.WalkRefused, match="whole"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_record_with_no_extent_is_could_not_check_not_a_pass():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    (tmp_state() / "read_gate_seen.json").write_text(
        json.dumps({"transcript": "t", "reads": [["Read", str(path)]]}), encoding="utf-8"
    )
    with pytest.raises(cw.WalkRefused, match="could not"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_the_ledger_never_holds_the_plain_receipt():
    """A receipt in the ledger payload could be had with a search and no Read."""
    from divineos.core.ledger import get_events

    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    events = [
        e
        for e in get_events(limit=200, order="desc", event_type="COUNCIL_LENS_LOADED")
        if (e.get("payload") or {}).get("walk_id") == w["walk_id"]
    ]
    assert events and all(token not in json.dumps(e) for e in events)


def test_the_seen_record_keeps_whether_each_read_was_whole():
    path = str(tmp_state() / "some_lens.txt")
    read_gate._accumulate_seen_reads("t", [("Read", path, {"file_path": path, "limit": 1})])
    kept = json.loads((tmp_state() / "read_gate_seen.json").read_text(encoding="utf-8"))
    assert kept["extents"][path] == "partial"
    read_gate._accumulate_seen_reads("t", [("Read", path, {"file_path": path})])
    kept = json.loads((tmp_state() / "read_gate_seen.json").read_text(encoding="utf-8"))
    assert kept["extents"][path] == "whole", "a whole read after a partial one is a whole read"
    read_gate._accumulate_seen_reads("t", [("Read", path, {"file_path": path, "offset": 5})])
    kept = json.loads((tmp_state() / "read_gate_seen.json").read_text(encoding="utf-8"))
    assert kept["extents"][path] == "whole", "a later partial read does not undo a whole one"


def test_a_delivery_recorded_inline_does_not_erase_the_extents():
    path = str(tmp_state() / "some_lens.txt")
    read_gate._accumulate_seen_reads("t", [("Read", path, {"file_path": path})])
    read_gate._record_inline_delivery(str(tmp_state() / "other.md"))
    kept = json.loads((tmp_state() / "read_gate_seen.json").read_text(encoding="utf-8"))
    assert kept["extents"][path] == "whole"


def test_an_unreadable_read_record_refuses_and_says_the_check_could_not_run():
    """The read gate fails open; for a walk that would be the old promise with nothing under it."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    (tmp_state() / "read_gate_seen.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(cw.WalkRefused, match="could not"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_a_read_of_some_other_file_does_not_count(tmp_path):
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    _path, token = _delivered(w, lens)
    _opened(tmp_path / "unrelated.txt")
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt=token)


def test_exclusion_costs_the_same_as_applying():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    path, token = _delivered(w, lens)
    reason = "this lens has nothing to say about a receipt lookup, and here is why in full"
    with pytest.raises(cw.WalkRefused, match="Read tool"):
        cw.exclude_lens(w["walk_id"], lens, reason, question=1, receipt=token)
    _opened(path)
    with pytest.raises(cw.WalkRefused, match="receipt"):
        cw.exclude_lens(w["walk_id"], lens, reason, question=1)
    cw.exclude_lens(w["walk_id"], lens, reason, question=1, receipt=token)


def test_a_delivery_from_before_receipts_existed_is_asked_to_be_delivered_again(monkeypatch):
    """No receipt on the old event means the check cannot be made, so it refuses rather than passes."""
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    monkeypatch.setattr(cw, "_new_receipt", lambda: None)
    cw.deliver_lens(lens, w["walk_id"])
    path = cw.lens_file(w["walk_id"], lens)
    _opened(path)
    with pytest.raises(cw.WalkRefused, match="again"):
        cw.apply_lens(w["walk_id"], lens, FINDING, question=1, receipt="anything")
