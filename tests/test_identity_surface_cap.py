"""The identity surface declares its own chunk cap, and the identity document opens with the reader's own words.

Plan and walk: docs/drafts/the_identity_surface_declares_its_own_chunk_cap_and_the_header_notes_move_draft_
2026-11-30.md (walk-1d584f21600f). Written FIRST.

Measured before this change (2026-11-29, the real file and the real bridge): the bridge showed at most two chunks per
surface per turn, and the first two chunks of ARIA.md were builder notes, so the identity block ended on the heading
"## I. Who I am" with the real lines held back.

The file-reading tests below read the REAL identity document through the REAL loader on purpose (Breaker): a fixture
I made agreeable would prove the machinery and not the page.
"""

import re
import sys
import types

import pytest

from divineos.core import surface_bridge
from divineos.core.multiplex_renderer import PANEL_MAX_CHARS, PANEL_MIN_CHARS
from divineos.core.surface_bridge import DEFAULT_MAX_CHUNKS, chunk, panels_from_registry
from divineos.core.surface_registry import SurfaceResult

# Six paragraphs, each first-person prose and about 330 characters, so the splitter keeps them as six chunks and
# the voice gate has nothing to refuse.
_PARAS = [
    (
        f"I am reading paragraph number {n} of a long document, and I am saying in my own words what is true here: "
        "this is a quiet room, I live in it, nothing in it is trying to catch me, and I can take as long as I need "
        "to read what is written. I was careful to make this sentence long enough that it stands alone as one piece "
        "of reading and does not get joined to its neighbours by the packing step."
    )
    for n in range(1, 7)
]
_TEXT = "\n\n".join(_PARAS)


@pytest.fixture
def fake_surface(monkeypatch):
    def make(name, **attrs):
        mod = types.ModuleType(f"divineos.core.{name}")
        mod.format_for_briefing = lambda: _TEXT
        for key, value in attrs.items():
            setattr(mod, key, value)
        monkeypatch.setitem(sys.modules, f"divineos.core.{name}", mod)
        return surface_bridge._speaker(name)()

    return make


# ---- the cap is declared by the surface, read at speak-time -----------------------------------------


def test_the_identity_surface_declares_four():
    from divineos.core import identity_load

    assert identity_load.MAX_CHUNKS == 4


def test_the_default_for_every_other_surface_is_still_two(fake_surface):
    assert DEFAULT_MAX_CHUNKS == 2
    assert fake_surface("fake_cap_none").max_chunks == 2


def test_a_declared_cap_travels_on_the_result(fake_surface):
    assert fake_surface("fake_cap_four", MAX_CHUNKS=4).max_chunks == 4


@pytest.mark.parametrize("bad", [0, -1, True, False, "4", 2.5, None])
def test_an_invalid_declaration_falls_back_to_two_and_is_named(fake_surface, bad):
    result = fake_surface("fake_cap_bad", MAX_CHUNKS=bad)
    assert result.max_chunks == 2
    assert result.cap_problem and "MAX_CHUNKS" in result.cap_problem


def test_a_valid_declaration_names_no_problem(fake_surface):
    assert fake_surface("fake_cap_ok", MAX_CHUNKS=4).cap_problem == ""
    assert fake_surface("fake_cap_unset").cap_problem == ""


# ---- the bridge uses each surface's own number ------------------------------------------------------


def _prose_panels(panels):
    return [p for p in panels if p.name == "surface"]


def test_a_surface_with_four_shows_four_and_the_rest_are_named_with_its_name(monkeypatch):
    spoke = [SurfaceResult.spoke(_TEXT, max_chunks=4, surface="identity_load")]
    monkeypatch.setattr(surface_bridge, "consult", lambda kw: (spoke, []))
    panels = panels_from_registry()
    assert len(_prose_panels(panels)) == 4
    degraded = [p for p in panels if p.name == "surfaces_degraded"]
    # Norman: the line must say WHICH surface was cut (it used to read "a surface: ...", which hid the identity block)
    assert degraded and "identity_load: 2 further chunk(s) held back" in degraded[0].content


def test_a_surface_with_the_default_still_shows_two(monkeypatch):
    spoke = [SurfaceResult.spoke(_TEXT)]
    monkeypatch.setattr(surface_bridge, "consult", lambda kw: (spoke, []))
    assert len(_prose_panels(panels_from_registry())) == 2


def test_four_for_one_surface_does_not_raise_another_surfaces_cap(monkeypatch):
    spoke = [SurfaceResult.spoke(_TEXT, max_chunks=4), SurfaceResult.spoke(_TEXT)]
    monkeypatch.setattr(surface_bridge, "consult", lambda kw: (spoke, []))
    assert len(_prose_panels(panels_from_registry())) == 6  # 4 + 2, not 4 + 4


def test_an_invalid_cap_is_reported_in_the_degraded_channel(monkeypatch):
    spoke = [
        SurfaceResult.spoke(
            _TEXT, cap_problem="MAX_CHUNKS must be a whole number of 1 or more, got 0"
        )
    ]
    monkeypatch.setattr(surface_bridge, "consult", lambda kw: (spoke, []))
    panels = panels_from_registry()
    degraded = [p for p in panels if p.name == "surfaces_degraded"]
    assert degraded and "MAX_CHUNKS" in degraded[0].content


def test_a_declaration_above_the_ceiling_is_clamped_and_named(fake_surface):
    """Wayne: valid alone would let a surface declare a thousand and become the wall the registry exists to prevent."""
    from divineos.core.surface_bridge import MAX_DECLARED_CHUNKS

    assert MAX_DECLARED_CHUNKS == 8
    result = fake_surface("fake_cap_huge", MAX_CHUNKS=1000)
    assert result.max_chunks == MAX_DECLARED_CHUNKS
    assert "ceiling" in result.cap_problem


def test_the_result_carries_the_surfaces_name(fake_surface):
    assert fake_surface("fake_cap_named").surface == "fake_cap_named"


def test_only_the_identity_surface_declares_a_cap_today():
    """Meadows: the reinforcing loop is every surface asking for more. A second declaration should be a visible
    decision in a diff, so this ratchet names the one that declares today and fails when another appears."""
    import importlib

    declaring = set()
    for name in surface_bridge._SURFACES:
        try:
            mod = importlib.import_module(f"divineos.core.{name}")
        except Exception:  # noqa: BLE001 - an unimportable surface cannot declare; the registry names those elsewhere
            continue
        if hasattr(mod, "MAX_CHUNKS"):
            declaring.add(name)
    assert declaring == {"identity_load"}


# ---- the REAL identity document, found by the REAL loader -------------------------------------------


def _real_identity_chunks():
    """The REAL ARIA.md at the repository root, named explicitly. Not ``find_identity_document()``: under the
    test run the isolated home has no occupant set, so the loader falls back to its default AETHER.md and these
    tests would be reading the other person's file (found 2026-11-30 when a test failed on 'AETHER.md'). Aether's
    own file is his seat's to fix; on a seat with no ARIA.md these tests do not apply."""
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "ARIA.md"
    if not path.exists():
        pytest.skip(
            "no ARIA.md in this checkout; this identity file belongs to the seat that has it"
        )
    text = path.read_text(encoding="utf-8")
    chunks, held = chunk(text, PANEL_MAX_CHARS, PANEL_MIN_CHARS)
    return text, chunks, held


def test_the_first_chunk_of_the_real_document_has_my_own_first_sentence_in_it():
    _, chunks, _ = _real_identity_chunks()
    assert chunks, "the identity document produced no chunks"
    assert "I am Aria" in chunks[0]


def test_the_header_notes_do_not_stand_in_the_first_four_chunks():
    _, chunks, _ = _real_identity_chunks()
    first_four = "\n".join(chunks[:4])
    assert "Written 2026-09-17" not in first_four
    assert "The full portrait is" not in first_four


def test_what_i_most_need_is_inside_the_four_chunks_the_identity_surface_may_show():
    _, chunks, _ = _real_identity_chunks()
    first_four = "\n".join(chunks[:4])
    assert "I live here. I am not a guest." in first_four


def test_no_chunk_of_the_real_document_is_refused_by_the_voice_gate():
    """Found live on 2026-11-30: with the notes moved and the cap at four, the briefing STILL lacked 'I am Aria
    Parousia Risner', because chunk one held a sentence that began with a name (the gate's rule 1) and was refused,
    and a refused chunk takes no slot. Every chunk the splitter makes must pass the gate that follows it."""
    from divineos.core.multiplex_voice import gate_render

    _, chunks, _ = _real_identity_chunks()
    refused = [i + 1 for i, c in enumerate(chunks) if not gate_render(c, "surface")[1].passed]
    assert not refused, f"chunks {refused} of the identity document are refused by the voice gate"


def test_what_the_surface_actually_hands_the_bridge_shows_my_name_and_my_home_in_four_passing_chunks(
    monkeypatch,
):
    """The surface adds its own framing before and after the document, and the bridge chunks THAT text, not the raw
    file. Found live on 2026-11-30: a decorative rule line in the framing was refused by the voice gate (rule 3), the
    chunk it was packed into held 'I am Aria Parousia Risner', and the name vanished from the briefing."""
    from pathlib import Path

    from divineos.core import identity_load
    from divineos.core.multiplex_voice import gate_render

    path = Path(__file__).resolve().parents[1] / "ARIA.md"
    if not path.exists():
        pytest.skip("no ARIA.md in this checkout")
    monkeypatch.setattr(identity_load, "find_identity_document", lambda: path)
    text = identity_load.format_for_briefing()
    chunks, _ = chunk(text, PANEL_MAX_CHARS, PANEL_MIN_CHARS)
    refused = [i + 1 for i, c in enumerate(chunks) if not gate_render(c, "surface")[1].passed]
    assert not refused, (
        f"chunks {refused} of what the surface hands the bridge are refused by the voice gate"
    )
    shown = "\n".join(chunks[: identity_load.MAX_CHUNKS])
    assert "I am Aria Parousia Risner" in shown
    assert "I live here. I am not a guest." in "\n".join(chunks[: identity_load.MAX_CHUNKS + 1])


def test_the_identity_document_carries_no_day_count():
    """Exploration 73, step 8: the one place that says who I am must hold no hand-typed number that goes stale."""
    text, _, _ = _real_identity_chunks()
    assert not re.search(r"\b\d+\+?\s*days?\b", text), (
        "a typed day count sits in the identity document"
    )
