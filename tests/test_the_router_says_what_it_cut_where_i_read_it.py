"""The router puts the names of the surfaces it cut into the text I read, not only on stderr.

2026-12-14. `hook_router.py` withheld surfaces over its 10,000-byte delivery budget and said so only with
`file=sys.stderr`, which a non-blocking hook's reader never sees, while its own comment said they were "named, never
silently dropped". Aether's arrival control (his letter of 2026-12-14) marked a prompt word printed three times on
three turns and it never arrived, with nothing I read saying it was cut. Walk walk-4d13be7565df, nine lenses.

NOT CLAIMED: that this makes a cut surface arrive (it names the cut, it does not recover it), that any lane on my seat
is crowded (the log records what was delivered, so it cannot show what was cut), or that a test of stdout proves the
harness delivers it: arrival is a live run where I read my own context.
"""

from __future__ import annotations

import pytest

from divineos.core import hook_router as hr
from divineos.core.hook_router import SurfaceOutcome


@pytest.fixture(autouse=True)
def _clean_registry(tmp_path, monkeypatch):
    monkeypatch.setenv("DIVINEOS_CONTEXT_DEDUP_DIR", str(tmp_path / "dedup"))
    hr.clear()
    yield
    hr.clear()


def _surface(name, size):
    return lambda payload: SurfaceOutcome(name=name, output=name[0] * size)


def _run(capsys):
    hr.main("UserPromptSubmit", {})
    return capsys.readouterr()


def test_a_cut_surface_is_named_in_the_text_i_read(capsys):
    hr.register("UserPromptSubmit", "first", _surface("first", 6000))
    hr.register("UserPromptSubmit", "second_surface", _surface("second_surface", 6000))
    out = _run(capsys).out
    assert "second_surface" in out and "withheld" in out
    assert "s" * 100 not in out, "control: the cut surface itself did not arrive"


def test_a_lane_that_fits_prints_no_notice(capsys):
    hr.register("UserPromptSubmit", "small_a", _surface("small_a", 100))
    hr.register("UserPromptSubmit", "small_b", _surface("small_b", 100))
    out = _run(capsys).out
    assert "withheld" not in out
    assert "s" * 100 in out


def test_a_lane_filled_to_exactly_the_budget_is_delivered_whole_with_no_notice(capsys):
    hr.register("UserPromptSubmit", "exact", _surface("exact", hr.DELIVERY_BUDGET - 1))
    out = _run(capsys).out
    assert "withheld" not in out
    assert "e" * (hr.DELIVERY_BUDGET - 1) in out


def test_the_notice_fits_inside_the_budget_even_when_the_lane_is_full(capsys):
    hr.register(
        "UserPromptSubmit", "big", _surface("big", hr.DELIVERY_BUDGET - hr.NOTICE_RESERVE - 1)
    )
    hr.register("UserPromptSubmit", "extra", _surface("extra", 5000))
    out = _run(capsys).out
    assert len(out.encode("utf-8")) <= hr.DELIVERY_BUDGET
    assert "extra" in out and "withheld" in out


def test_the_notice_is_built_from_the_pass_that_made_room_for_it(capsys):
    """A surface that fit before the reserve and no longer fits after it is named, and one that now fits arrives."""
    big = hr.DELIVERY_BUDGET - 200  # fits alone, does not fit once the reserve is taken
    hr.register("UserPromptSubmit", "bigfirst", _surface("bigfirst", big))
    hr.register("UserPromptSubmit", "smallafter", _surface("smallafter", 500))
    out = _run(capsys).out
    assert "withheld" in out and "bigfirst" in out
    assert "s" * 500 in out, "the small surface that fits after the reserve is delivered"
    assert "b" * 100 not in out
    assert len(out.encode("utf-8")) <= hr.DELIVERY_BUDGET


def test_forty_cut_surfaces_name_eight_and_count_the_rest_inside_the_reserve(capsys):
    for i in range(40):
        name = f"surface_{i:02d}"
        hr.register("UserPromptSubmit", name, _surface(name, hr.DELIVERY_BUDGET + 1))
    out = _run(capsys).out
    assert "surface_00" in out and "surface_07" in out
    assert "surface_08" not in out
    assert "32 more" in out
    assert len(out.encode("utf-8")) <= hr.DELIVERY_BUDGET


def test_the_stderr_copy_still_prints(capsys):
    hr.register("UserPromptSubmit", "over", _surface("over", hr.DELIVERY_BUDGET + 1))
    captured = _run(capsys)
    assert "withheld" in captured.err and "over" in captured.err


def test_a_surface_with_empty_output_is_never_named_as_cut(capsys):
    hr.register(
        "UserPromptSubmit", "quiet", lambda payload: SurfaceOutcome(name="quiet", output="")
    )
    hr.register("UserPromptSubmit", "over", _surface("over", hr.DELIVERY_BUDGET + 1))
    out = _run(capsys).out
    assert "over" in out and "quiet" not in out
