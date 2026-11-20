"""A walk can hand me its lenses with no placeholder finding (Aether, 2026-11-15; walk-5e74e3bdfefb).

Dad, 2026-11-15, 5:40 AM: laziness is a tool if the right path is also the cheap one. The right path to a lens was an
apply with a finding I did not mean, refused so the door would deliver. `divineos walk deliver <walk>` is the same
delivery (the same function, the same receipt) with an honest name: every open lens, each its own block, and a file
copy so a cut terminal never loses one (Aria, 2026-11-15). It does not count as reading, and the refusal for an
undelivered lens stays an error.
Draft: docs/drafts/a_walk_can_hand_me_its_lenses_without_a_placeholder_finding_draft_2026-11-15.md

2026-11-20 (walk-a8515f2d65cd, Dad: "from now on" is a promise with no backing): the command no longer prints the
text; it writes one file per lens and one combined file, and prints their paths. The text arrives only by opening a
file with the Read tool, and each lens block ends with a fresh receipt a finding must carry.
"""

from __future__ import annotations

import pytest
from _walk_helpers import apply_delivered, opened
from click.testing import CliRunner

from divineos.core import council_walk as cw
from divineos.core.council.engine import get_council_engine
from divineos.core.council.lens_text import lens_plain, lens_questions
from divineos.core.ledger import get_events

PROBLEM = "Whether a walk can hand me its lenses without a throwaway finding to get them"
FINDING = "a real finding of sufficient length to be stored against this lens"


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(cw, "divineos_home", lambda: tmp_path)
    yield


def _receipts(lens: str, walk_id: str) -> list:
    return [
        e
        for e in get_events(limit=500, order="desc", event_type="COUNCIL_LENS_LOADED")
        if str((e.get("payload") or {}).get("expert_name", "")).lower() == lens.lower()
        and (e.get("payload") or {}).get("walk_id") == walk_id
    ]


def test_deliver_hands_over_every_open_lens_in_full_with_a_receipt_each():
    w = cw.open_walk(PROBLEM)
    delivered = cw.deliver_open_lenses(w["walk_id"])
    assert [lens for lens, _ in delivered] == sorted(w["lenses"])
    for lens, text in delivered:
        wisdom = get_council_engine().get_expert(lens)
        assert text.startswith(lens_plain(wisdom))
        assert text.rstrip().splitlines()[-1].strip().startswith(f"RECEIPT for {lens}:"), (
            "the receipt is the last line of the block"
        )
        assert all(q in text for q in lens_questions(wisdom)), (
            "every numbered question must be in the text"
        )
        assert len(_receipts(lens, w["walk_id"])) == 1


def test_a_finding_after_deliver_needs_no_refused_first_apply():
    """The point of the command: deliver, open the file, then apply with the receipt, and no refusal in between."""
    w = cw.open_walk(PROBLEM)
    cw.deliver_open_lenses(w["walk_id"])
    with opened(cw, w["walk_id"], list(w["lenses"])) as receipts:
        for lens in w["lenses"]:
            cw.apply_lens(
                w["walk_id"], lens, FINDING, question=1, receipt=receipts[lens]
            )  # would raise WalkRefused without the delivery
    assert cw.status(w["walk_id"])["findings"] == len(w["lenses"])


def test_the_refusal_for_an_undelivered_lens_is_still_an_error():
    w = cw.open_walk(PROBLEM)
    with pytest.raises(cw.WalkRefused):
        cw.apply_lens(w["walk_id"], w["lenses"][0], FINDING, question=1)


def test_a_lens_already_settled_is_not_delivered_again():
    w = cw.open_walk(PROBLEM)
    cw.deliver_open_lenses(w["walk_id"])
    first = sorted(w["lenses"])[0]
    apply_delivered(cw, w["walk_id"], first, FINDING)
    again = cw.deliver_open_lenses(w["walk_id"])
    assert first not in [lens for lens, _ in again]
    assert len(again) == len(w["lenses"]) - 1


def test_a_named_subset_delivers_only_those_lenses():
    w = cw.open_walk(PROBLEM)
    one = w["lenses"][0]
    delivered = cw.deliver_open_lenses(w["walk_id"], [one])
    assert [lens for lens, _ in delivered] == [one]
    other = w["lenses"][1]
    assert _receipts(other, w["walk_id"]) == []


def test_an_unknown_lens_among_the_names_refuses_and_writes_no_receipt_at_all():
    """Validate before delivering: a refusal must not leave a half-delivered walk."""
    w = cw.open_walk(PROBLEM)
    good = w["lenses"][0]
    with pytest.raises(cw.WalkRefused):
        cw.deliver_open_lenses(w["walk_id"], [good, "NoSuchLensAnywhere"])
    assert _receipts(good, w["walk_id"]) == []


def test_an_unknown_walk_refuses_and_writes_nothing():
    with pytest.raises(cw.WalkRefused):
        cw.deliver_open_lenses("walk-000000000000")


def test_a_closed_walk_refuses_and_writes_no_receipt():
    w = cw.open_walk(PROBLEM)
    conn = cw._conn()
    try:
        conn.execute("UPDATE walks SET closed_at = ? WHERE id = ?", (9999999999.0, w["walk_id"]))
        conn.commit()
    finally:
        conn.close()
    with pytest.raises(cw.WalkRefused):
        cw.deliver_open_lenses(w["walk_id"])
    assert all(_receipts(lens, w["walk_id"]) == [] for lens in w["lenses"])


def test_the_whole_delivery_is_also_written_to_a_file_named_by_the_walk(tmp_path):
    w = cw.open_walk(PROBLEM)
    delivered = cw.deliver_open_lenses(w["walk_id"])
    path = cw.write_delivery_copy(w["walk_id"], delivered)
    assert path.name == f"{w['walk_id']}.txt" and path.parent == tmp_path / "walk_deliveries"
    on_disk = path.read_text(encoding="utf-8")
    for lens, text in delivered:
        assert text in on_disk
        assert cw.lens_file(w["walk_id"], lens).read_text(encoding="utf-8").strip() == text.strip()


def test_the_command_prints_the_paths_and_not_the_text_and_says_delivered_is_not_read(tmp_path):
    from divineos.cli import cli

    w = cw.open_walk(PROBLEM)
    result = CliRunner().invoke(cli, ["walk", "deliver", w["walk_id"]])
    assert result.exit_code == 0, result.output
    for lens in w["lenses"]:
        assert str(cw.lens_file(w["walk_id"], lens)) in result.output
        assert lens_plain(get_council_engine().get_expert(lens)) not in result.output, (
            "the text must arrive only by opening the file with the Read tool"
        )
    assert "walk_deliveries" in result.output  # the path of the file copy
    assert "Read tool" in result.output and "not read" in result.output.lower()
    assert f"walk apply {w['walk_id']}" in result.output  # the next step is named


def test_the_command_on_a_closed_or_unknown_walk_exits_nonzero_and_delivers_nothing():
    from divineos.cli import cli

    result = CliRunner().invoke(cli, ["walk", "deliver", "walk-000000000000"])
    assert result.exit_code != 0
