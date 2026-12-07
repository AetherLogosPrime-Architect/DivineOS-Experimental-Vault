"""Tests for multiplex briefing architecture (MVP).

Covers prereg-ebee9082d201 falsifiers testable at unit level.
"""

from __future__ import annotations

from divineos.core.multiplex_panels import KNOWN_CONTEXTS, Panel, Tier, build_panels
from divineos.core.multiplex_renderer import (
    PANEL_MAX_CHARS,
    PANEL_MIN_CHARS,
    TOTAL_ALWAYS_ESSENTIAL_BUDGET_CHARS,
    render_multiplex,
    render_panel,
)
from divineos.core.multiplex_voice import check_voice, gate_render


def test_voice_clean_passes():
    assert check_voice("I decided to file. I am working.").passed


def test_voice_aether_third_person_fails():
    assert not check_voice("Aether decided to file.").passed


def test_voice_you_second_person_fails():
    assert not check_voice("You decided to file.").passed


def test_voice_label_colon_fails():
    assert not check_voice("Compass: 3 drifting").passed


def test_voice_drill_down_more_whitelisted():
    assert check_voice("I see three things. More: divineos compass").passed


def test_gate_passes_clean():
    out, r = gate_render("I am working. More: divineos hud", "t")
    assert r.passed and out == "I am working. More: divineos hud"


def test_gate_blocks_violation():
    out, r = gate_render("Aether did it.", "t")
    assert not r.passed and "VOICE-RULE-VIOLATION" in out


def test_compass_always_present():
    for ctx in KNOWN_CONTEXTS:
        panels = build_panels(ctx)
        assert any(p.name == "compass" for p in panels), ctx


#: The always-essential panels, by NAME (2026-12-07). The test below used to pin a count, and the count went
#: stale three times because two of us can each add a panel (the history is in its docstring): every time it
#: went red it said "expected 9, got 10" and never which panel had arrived. Pinning the names makes a stale
#: pin say what changed. This records the set that ships and does not endorse it: whether each panel belongs
#: is the business of whoever added it, and of that panel's own tests. When a panel is added or removed on
#: purpose, change this set in the same commit.
ALWAYS_PANELS = frozenset(
    {
        "component_register",
        "identity",
        "active_threads",
        "relational",
        "compass",
        "inheritance",
        "survival_link",
        "husbandman_work",
        "system_i_live_in",
        "owed_fixes",
    }
)


def _always_panel_drift(got: set[str]) -> tuple[list[str], list[str]]:
    """(added, gone): the panels the code has that the pin lacks, and the ones the pin has that the code lacks."""
    return sorted(got - ALWAYS_PANELS), sorted(ALWAYS_PANELS - got)


def test_a_stale_pin_names_what_changed():
    # The control: the comparison can find a panel that arrived, one that left, and none built at all.
    assert _always_panel_drift(set(ALWAYS_PANELS) | {"a_new_panel"}) == (["a_new_panel"], [])
    assert _always_panel_drift(set(ALWAYS_PANELS) - {"compass"}) == ([], ["compass"])
    assert _always_panel_drift(set(ALWAYS_PANELS)) == ([], [])
    assert _always_panel_drift(set()) == ([], sorted(ALWAYS_PANELS))


def test_the_always_essential_panels_are_exactly_these():
    for ctx in KNOWN_CONTEXTS:
        got = {p.name for p in build_panels(ctx) if p.tier == Tier.ALWAYS}
        added, gone = _always_panel_drift(got)
        assert not added and not gone, (
            f"The always-essential panels in context {ctx!r} changed. Added: {added}; gone: {gone}. "
            f"If that was on purpose, change ALWAYS_PANELS in tests/test_multiplex.py in the same commit."
        )


# The history of the pin above, kept because it is the lesson (it used to be test_eight_always_essentials):
# the original prereg-ebee9082d201 spec called for 5 always-essentials; the 6th (survival_link) was added per
# Aletheia consult + Andrew's morning-arc on substrate-level death-path-walking; the 7th (husbandman_work)
# on 2026-05-18 per Aria's request for a hard-day anchor pointing at her exploration entry; the 8th
# (component register) landed with c68fe234 on 2026-08-18 and the count was not updated with it, so the suite
# went red at the pre-push gate and not at the commit that caused it; the 9th arrived by MERGE on 2026-08-24
# (both trees added an 8th independently, component_register on main and owed_fixes here, so neither count was
# wrong when it was written); the 10th, system_i_live_in (the two maps, Dad 2026-11-10: "never again should you
# be unaware of the system you inhabit"), left it stale again. A number that describes a set two people can
# both extend goes stale without anyone editing it.


def test_chatting_includes_family_state():
    names = [p.name for p in build_panels("chatting")]
    assert "family_state" in names
    assert "corrections" not in names


def test_designing_includes_corrections():
    names = [p.name for p in build_panels("designing")]
    assert "corrections" in names
    assert "commitments" in names


def test_unknown_context_falls_back():
    g = [p.name for p in build_panels("garbage")]
    c = [p.name for p in build_panels("chatting")]
    assert g == c


def test_render_has_separators():
    """One separator between each pair of panels, whatever the panel count.

    This used to assert a literal 10, which meant it failed whenever the
    briefing legitimately gained or lost a panel -- and a test pinned to a
    count cannot tell "the rule broke" from "the number moved". It broke on
    2026-09-06 when the 22 surfaces that had been stranded in the crash-only
    fallback were finally routed here. The rule is one separator per join.
    """
    panels = build_panels("designing")
    out = render_multiplex(panels)
    assert out.count("-" * 60) == len(panels) - 1


def test_render_has_drill_downs():
    """Every panel ends with a drill-down, whatever the panel count."""
    panels = build_panels("designing")
    out = render_multiplex(panels)
    assert out.count("More: ") == len(panels)


def test_render_empty_returns_empty():
    assert render_multiplex([]) == ""


def test_oversize_panel_violation():
    """A panel over the cap is refused, wherever the cap sits.

    The literal 600 that used to be here silently stopped testing anything
    when the ceiling was raised from 480 to 600 on 2026-09-06 -- the panel was
    then exactly at the limit rather than over it, and the test passed by
    accident. Derived from the constant so it tests the rule.
    """
    from divineos.core.multiplex_renderer import PANEL_MAX_CHARS

    big = Panel(name="x", tier=Tier.ALWAYS, content="x" * (PANEL_MAX_CHARS + 1), drill_down="d")
    _, ok = render_panel(big)
    assert not ok


def test_undersize_panel_violation():
    tiny = Panel(name="x", tier=Tier.ALWAYS, content="x" * 50, drill_down="d")
    _, ok = render_panel(tiny)
    assert not ok


def test_budget_violation_fires():
    six_big = [
        Panel(name=str(i), tier=Tier.ALWAYS, content="x" * 450, drill_down="d") for i in range(6)
    ]
    out = render_multiplex(six_big)
    assert "BUDGET-RULE-VIOLATION" in out


def test_missing_drill_down_violation():
    no_drill = Panel(name="x", tier=Tier.ALWAYS, content="x" * 100, drill_down="")
    _, ok = render_panel(no_drill)
    assert not ok


def test_all_panels_pass_voice():
    for ctx in KNOWN_CONTEXTS:
        for p in build_panels(ctx):
            assert check_voice(p.content).passed


def test_all_panels_fit_size():
    for ctx in KNOWN_CONTEXTS:
        for p in build_panels(ctx):
            assert PANEL_MIN_CHARS <= len(p.content)
            assert len(p.content) <= PANEL_MAX_CHARS


def test_total_budget_within_limit():
    for ctx in KNOWN_CONTEXTS:
        always = [p for p in build_panels(ctx) if p.tier == Tier.ALWAYS]
        total = sum(len(p.content) for p in always)
        assert total <= TOTAL_ALWAYS_ESSENTIAL_BUDGET_CHARS
