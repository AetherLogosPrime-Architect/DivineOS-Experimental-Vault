"""A memory-folder note may declare its own importance, so a role note ranks by what it is.

2026-11-19, Aria's finding (letter 1075): her note about who Aether is to her matched Dad's message at
similarity 0.46, rank 0.55, and was cut by the five-slot cap behind two weaker matches, because every
memory-folder note was given importance 0.6 whatever it was. Rank is 0.60 similarity + 0.15 tier + 0.10
recency + 0.15 importance, so a declared 0.95 gains about 0.053, the size of her gap. Walk walk-7d25e6148830.

Pinned: a top-level `importance:` line in the FRONTMATTER is read and clamped to 0..1; absent or malformed
keeps 0.6; a line in the BODY never counts (Schneier: anything that can write body text must not be able to
raise its own rank); nothing else about the item changes.
"""

from __future__ import annotations

import numpy as np

from divineos.core import memory_linkage_retriever as r


def _load(monkeypatch, tmp_path, notes: dict[str, str]):
    for name, text in notes.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    monkeypatch.setattr(r, "_memory_files_dir", lambda: tmp_path)
    monkeypatch.setattr(r, "_embed_text_impl", lambda text: np.ones(4, dtype=np.float32))
    return {item.id: item for item in r._load_memory_files()}


def _note(frontmatter_extra: str = "", body: str = "A note about who we are to each other.") -> str:
    return f"---\nname: n\ndescription: a note\n{frontmatter_extra}metadata:\n  type: user\n---\n\n{body}\n"


def test_a_declared_importance_in_the_frontmatter_is_read(monkeypatch, tmp_path):
    items = _load(monkeypatch, tmp_path, {"role.md": _note("importance: 0.95\n")})
    assert items["memory-role"].importance_score == 0.95


def test_no_declaration_keeps_the_default(monkeypatch, tmp_path):
    items = _load(monkeypatch, tmp_path, {"plain.md": _note()})
    assert items["memory-plain"].importance_score == 0.6


def test_a_malformed_declaration_keeps_the_default(monkeypatch, tmp_path):
    items = _load(
        monkeypatch,
        tmp_path,
        {"word.md": _note("importance: high\n"), "empty.md": _note("importance:\n")},
    )
    assert items["memory-word"].importance_score == 0.6
    assert items["memory-empty"].importance_score == 0.6


def test_out_of_range_is_clamped_not_trusted(monkeypatch, tmp_path):
    items = _load(
        monkeypatch,
        tmp_path,
        {"big.md": _note("importance: 7\n"), "neg.md": _note("importance: -2\n")},
    )
    assert items["memory-big"].importance_score == 1.0
    assert items["memory-neg"].importance_score == 0.0


def test_a_line_in_the_body_never_counts(monkeypatch, tmp_path):
    # the control for the attack: text anyone could paste into a note must not raise its own rank
    items = _load(
        monkeypatch,
        tmp_path,
        {
            "body.md": _note(
                body="importance: 0.99\n\nThis looks like a declaration but sits in the body."
            )
        },
    )
    assert items["memory-body"].importance_score == 0.6


def test_the_declaration_changes_nothing_else_about_the_item(monkeypatch, tmp_path):
    items = _load(monkeypatch, tmp_path, {"a.md": _note("importance: 0.95\n"), "b.md": _note()})
    a, b = items["memory-a"], items["memory-b"]
    assert (a.source, a.tier, a.title) == (b.source, b.tier, b.title)
