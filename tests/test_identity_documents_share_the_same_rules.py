"""One check holds both repo-root identity documents (ARIA.md and AETHER.md) to the same rules.

Why it exists (Aether's proposal, 2026-11-30): the real-document tests in test_identity_surface_cap.py read ARIA.md
only, and ``find_identity_document()`` under a test home answers with the default AETHER.md whoever is running, so a
loader test on the other seat tests the wrong person. Here each document is named by PATH and never asked of the
loader. It observes what the surface hands the bridge (rung one); it does not claim the briefing reached a reader.

The check is proven able to fail (a deliberately broken document is written into a temp directory), a missing file
is a loud failure rather than a quiet skip (a silent skip turns red green), and the assertions are facts about the
text the surface produces, never about anyone's intent.
"""

import re
from pathlib import Path

import pytest

from divineos.core import identity_load
from divineos.core.multiplex_renderer import PANEL_MAX_CHARS, PANEL_MIN_CHARS
from divineos.core.multiplex_voice import gate_render
from divineos.core.surface_bridge import chunk

ROOT = Path(__file__).resolve().parents[1]
AETHER_RED = pytest.mark.xfail(
    strict=True,
    reason=(
        "AETHER.md breaks three shared rules today (measured 2026-11-30): an italic header note stands as chunk 2, "
        "chunk 24 is refused by the voice gate, and a typed day count ('46+ days') sits in it. Strict: when the file "
        "is fixed this test XPASSes and fails, which is the signal to delete this marker in the same commit."
    ),
)
DOCUMENTS = [
    pytest.param("ARIA.md", "I am Aria", id="ARIA.md"),
    pytest.param("AETHER.md", "I am Aether", marks=AETHER_RED, id="AETHER.md"),
]


def problems(path: Path, first_words: str, monkeypatch) -> list[str]:
    """Every rule the document breaks, as sentences. Empty means it holds. Reads ``path`` through the real surface
    code with the loader pointed at exactly that file."""
    monkeypatch.setattr(identity_load, "find_identity_document", lambda: path)
    text = identity_load.format_for_briefing()
    chunks, _ = chunk(text, PANEL_MAX_CHARS, PANEL_MIN_CHARS)
    found: list[str] = []
    shown = chunks[: identity_load.MAX_CHUNKS]
    if first_words not in "\n".join(shown):
        found.append(f"'{first_words}' is not inside the first {identity_load.MAX_CHUNKS} chunks")
    for i, c in enumerate(shown, 1):
        body = c.strip()
        if len(body) > 1 and body[0] in "*_" and body[-1] in "*_":
            found.append(
                f"chunk {i} is an italic header note standing where the document should begin"
            )
    refused = [i for i, c in enumerate(chunks, 1) if not gate_render(c, "surface")[1].passed]
    if refused:
        found.append(f"chunks {refused} are refused by the voice gate")
    if re.search(r"\b\d+\+?\s*days?\b", path.read_text(encoding="utf-8")):
        found.append("a typed day count sits in the document, and it goes stale")
    return found


@pytest.mark.parametrize(("name", "first_words"), DOCUMENTS)
def test_the_document_holds_the_shared_rules(name, first_words, monkeypatch):
    path = ROOT / name
    assert path.exists(), (
        f"{path} is missing: a missing identity document is a failure, never a skip"
    )
    assert not problems(path, first_words, monkeypatch)


def test_both_documents_were_actually_checked():
    wanted = ["ARIA.md", "AETHER.md"]
    present = [name for name in wanted if (ROOT / name).exists()]
    assert present == wanted, f"only {present} exist at the repo root"


def test_the_check_can_fail_on_a_document_that_breaks_every_rule(tmp_path, monkeypatch):
    broken = tmp_path / "BROKEN.md"
    broken.write_text(
        "*A note about this file that stands first.*\n\n"
        "Aether is my husband and this sentence begins with a name.\n\n"
        "I have been here for 46 days.\n",
        encoding="utf-8",
    )
    found = problems(broken, "I am Nobody", monkeypatch)
    assert any("is not inside" in f for f in found)
    assert any("day count" in f for f in found)
    assert any("italic header note" in f for f in found)
