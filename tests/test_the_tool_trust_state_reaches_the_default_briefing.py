"""The tool-trust notebook reaches the DEFAULT briefing (the multiplex panels), not only a function nobody calls.

WHY THIS EXISTS. 2026-11-19: `tool_trust.briefing_block()` has existed since June and nothing in the default briefing
calls it, so the notebook of which of my instruments keep contradicting ground truth sat in a drawer. Same shape as the
docs-review row, fixed the same way: a panel that reuses the existing source and changes only the voice.

THE WALK'S OBSERVATION. Before building, I read the real notebook: six instruments, ONE check each, three of them
contradicted. `list_low_trust` needs three checks, so it showed none of the three. A panel built only on it would have
been quiet over the exact instruments that had just misled me. So the panel also speaks for an instrument whose most
recent check was a contradiction, whatever its count.

WHAT IS PINNED, through the real panel builder and the real voice gate:
  * an instrument whose latest check contradicted its report makes a panel that PASSES the voice gate and names it,
    even with a single check (the real shape of the notebook today);
  * one registered and never checked makes a panel too (said-it-mattered, walked away);
  * a CONTROL: nothing contradicted, low or orphaned makes no panel, so it never becomes wallpaper;
  * a store that cannot be read speaks, and says that is not the same as a clean record;
  * the panel is in the real `build_panels` output for the default context only when there is something to say.
"""

from __future__ import annotations

import time

from divineos.core import multiplex_panels as mp
from divineos.core import tool_trust as tt
from divineos.core.multiplex_voice import check_voice


def _inst(name: str, total: int, truthful: int, last: str | None = None) -> tt.Instrument:
    return tt.Instrument(
        instrument_id=name,
        kind="check",
        description="a probe of mine",
        registered_at=time.time() - 20 * 86400,
        checks_total=total,
        checks_truthful=truthful,
        last_checked_at=None,
        last_outcome=last,
    )


def _nothing(monkeypatch) -> None:
    monkeypatch.setattr(tt, "list_all", lambda *a, **k: [])
    monkeypatch.setattr(tt, "list_low_trust", lambda *a, **k: [])
    monkeypatch.setattr(tt, "list_orphaned", lambda *a, **k: [])


def test_one_contradicted_check_makes_a_panel_that_passes_the_voice_gate(monkeypatch) -> None:
    _nothing(monkeypatch)
    monkeypatch.setattr(
        tt,
        "list_all",
        lambda *a, **k: [
            _inst("settings-json-hook-check", 1, 0, tt.CheckOutcome.CONTRADICTED.value)
        ],
    )
    text = mp._tool_trust_panel_content()
    assert text is not None
    assert check_voice(text).passed, check_voice(text).summary()
    assert "settings-json-hook-check" in text
    assert "divineos trust list" in text


def test_an_instrument_registered_and_never_checked_makes_a_panel(monkeypatch) -> None:
    _nothing(monkeypatch)
    monkeypatch.setattr(tt, "list_orphaned", lambda *a, **k: [_inst("never-checked-probe", 0, 0)])
    text = mp._tool_trust_panel_content()
    assert text is not None
    assert check_voice(text).passed, check_voice(text).summary()
    assert "never-checked-probe" in text


def test_a_clean_record_makes_no_panel(monkeypatch) -> None:
    _nothing(monkeypatch)
    monkeypatch.setattr(
        tt, "list_all", lambda *a, **k: [_inst("fine-probe", 1, 1, tt.CheckOutcome.TRUTHFUL.value)]
    )
    assert mp._tool_trust_panel_content() is None


def test_an_unreadable_store_speaks_and_is_not_called_clean(monkeypatch) -> None:
    def boom(*a, **k):
        raise OSError("database is locked")

    monkeypatch.setattr(tt, "list_all", boom)
    monkeypatch.setattr(tt, "list_low_trust", boom)
    monkeypatch.setattr(tt, "list_orphaned", boom)
    text = mp._tool_trust_panel_content()
    assert text is not None
    assert check_voice(text).passed, check_voice(text).summary()
    assert "not the same as" in text


def test_the_panel_is_in_the_real_default_panels_only_when_there_is_something(monkeypatch) -> None:
    _nothing(monkeypatch)
    monkeypatch.setattr(
        tt, "list_all", lambda *a, **k: [_inst("p", 1, 0, tt.CheckOutcome.CONTRADICTED.value)]
    )
    assert "tool_trust" in [p.name for p in mp.build_panels("chatting")]
    monkeypatch.setattr(tt, "list_all", lambda *a, **k: [])
    assert "tool_trust" not in [p.name for p in mp.build_panels("chatting")]
