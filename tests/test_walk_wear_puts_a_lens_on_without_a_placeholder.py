"""`walk wear` delivers a lens for one walk with no placeholder finding, and the walk says where the door is.

2026-12-14. The only door that delivered a lens was a refusal of a finding, so every walk began with a junk apply to
get the template (Dad, 2026-11-12: they are lenses you wear, not templates to feed and read; the fix was designed that
day and never built, and I walked the old path twice on 2026-12-14). Walk walk-9456d54bfda4, nine lenses.

NOT CLAIMED: that this makes the batching shape impossible (eight findings in one command stay possible; a hook that
refuses two apply calls on one line is a separate piece), or that the placeholder degraded any walk (Pearl: my data
does not show it). It makes the honest door exist and visible.
"""

from __future__ import annotations

import time

import click
import pytest
from click.testing import CliRunner

from divineos.cli.council_walk_commands import register
from divineos.core import council_walk as cw
from divineos.core.council.engine import get_council_engine
from divineos.core.council.lens_text import lens_plain
from divineos.core.ledger import get_events

PROBLEM = (
    "Whether a lens can be put on for a walk without first typing a placeholder finding to get it"
)
FINDING = "a real finding of sufficient length to be stored against this lens"


@pytest.fixture(autouse=True)
def _isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(cw, "divineos_home", lambda: tmp_path)
    yield


def _finding(lens):
    """A finding that names one of the lens's methods and quotes its own step, so it passes whether or not this tree
    also carries the contact rule at apply time (my working copy does; main did not when this was written)."""
    method = get_council_engine().get_expert(lens).core_methodologies[0]
    return f"[{method.name}] {method.steps[0]}. {method.description}. {FINDING}"


def _receipts(lens, walk_id):
    return [
        e
        for e in get_events(limit=500, order="desc", event_type="COUNCIL_LENS_LOADED")
        if str((e.get("payload") or {}).get("expert_name", "")).lower() == lens.lower()
        and (e.get("payload") or {}).get("walk_id") == walk_id
    ]


def _cli():
    @click.group()
    def cli() -> None:
        pass

    register(cli)
    return cli


def test_wear_returns_the_lens_text_and_records_a_delivery_for_this_walk():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    assert _receipts(lens, w["walk_id"]) == []
    text = cw.wear_lens(w["walk_id"], lens)
    assert text == lens_plain(get_council_engine().get_expert(lens))
    assert _receipts(lens, w["walk_id"]) != []


def test_a_real_finding_is_accepted_after_wear_with_no_placeholder():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    cw.wear_lens(w["walk_id"], lens)
    time.sleep(0.01)
    cw.apply_lens(w["walk_id"], lens, _finding(lens), question=1)  # no refusal first
    row = next(r for r in cw.status(w["walk_id"])["lenses"] if r["lens"] == lens)
    assert row["state"] == "APPLIED"


def test_wear_of_a_lens_not_on_the_walk_is_refused():
    w = cw.open_walk(PROBLEM)
    with pytest.raises(cw.WalkRefused):
        cw.wear_lens(w["walk_id"], "NotALensAnyoneSeated")


def test_wear_of_an_empty_lens_name_is_refused():
    w = cw.open_walk(PROBLEM)
    with pytest.raises(cw.WalkRefused):
        cw.wear_lens(w["walk_id"], "")


def test_wear_of_a_lens_already_settled_is_refused():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    cw.wear_lens(w["walk_id"], lens)
    cw.apply_lens(w["walk_id"], lens, _finding(lens), question=1)
    with pytest.raises(cw.WalkRefused) as caught:
        cw.wear_lens(w["walk_id"], lens)
    assert "already settled" in str(caught.value)


def test_wear_on_a_closed_walk_is_refused():
    w = cw.open_walk(PROBLEM)
    conn = cw._conn()
    try:
        conn.execute("UPDATE walks SET closed_at = ? WHERE id = ?", (time.time(), w["walk_id"]))
        conn.commit()
    finally:
        conn.close()
    with pytest.raises(cw.WalkRefused) as caught:
        cw.wear_lens(w["walk_id"], w["lenses"][0])
    assert "closed" in str(caught.value)


def test_wearing_twice_is_allowed_and_one_finding_still_settles_it():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    cw.wear_lens(w["walk_id"], lens)
    cw.wear_lens(w["walk_id"], lens)
    cw.apply_lens(w["walk_id"], lens, _finding(lens), question=1)
    row = next(r for r in cw.status(w["walk_id"])["lenses"] if r["lens"] == lens)
    assert row["state"] == "APPLIED"


def test_the_first_refusal_for_an_undelivered_lens_names_the_wear_command():
    w = cw.open_walk(PROBLEM)
    lens = w["lenses"][0]
    with pytest.raises(cw.WalkRefused) as caught:
        cw.apply_lens(w["walk_id"], lens, _finding(lens), question=1)
    assert f"divineos walk wear {w['walk_id']} {lens}" in str(caught.value)


def test_the_open_command_prints_the_wear_command_where_i_stand():
    out = CliRunner().invoke(_cli(), ["walk", "open", PROBLEM])
    assert out.exit_code == 0, out.output
    assert "divineos walk wear" in out.output


def test_the_wear_command_says_what_it_recorded_and_that_the_wearing_is_mine_and_what_comes_next():
    cli = _cli()
    opened = cw.open_walk(PROBLEM)
    lens = opened["lenses"][0]
    out = CliRunner().invoke(cli, ["walk", "wear", opened["walk_id"], lens])
    assert out.exit_code == 0, out.output
    assert lens_plain(get_council_engine().get_expert(lens)) in out.output
    assert "recorded a delivery" in out.output
    assert "still mine" in out.output
    assert f"divineos walk apply {opened['walk_id']} {lens}" in out.output
