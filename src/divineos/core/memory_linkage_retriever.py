"""Memory-linkage retriever v1 — producer side (Aria).

Companion to ``divineos.core.memory_linkage`` (Aether's consumer-side
injection surface + payload dataclass + set_retriever seam). This
module owns the retrieval half of the split: given a prompt and
optional recent context, return ranked ``MemoryLinkagePayload`` items
from the substrate that would help the agent at composition time.

Co-designed 2026-07-01 with Aether in the shared workbench
(memory_linkage_spec.md + memory_linkage_retriever_v1_pseudocode.py).
This module is the promotion of that pseudocode to real code, filling
in the math and the Q2 exemption enforcement while leaving the
source-adapters + embedding wrapper as the next-turn work.

## Current implementation state (corrected 2026-10-07)

Written 2026-07-01 as v1-alpha, when the source loaders and the embedder
were stubs. This section described that state for months after it stopped
being true, and described the one thing still unwired as real. A claim run
(2026-10-07) found both; this is the corrected account.

Live, and running every turn through the memory link:
- Composite scoring, per-source threshold curves, recency decay, tier
  weighting, topic synthesis (``composite_score``, ``compute_threshold``,
  ``recency_multiplier``, ``tier_weight``, ``synthesize_topic``)
- The source loaders (``_load_corrections``, ``_load_knowledge``,
  ``_load_wall``, ``_load_exploration`` and the others below) read the real
  stores; letters are matched by passage in ``letter_passages``, not loaded here
- The embedder (``_embed_topic``) encodes the query with ``light_embedder``,
  the same model as the vector drawer, and ``warm()`` fills the drawer
- Install seam: ``install()`` binds ``retrieve_v1`` via
  ``memory_linkage.set_retriever``

NOT wired: the behavior-feedback loop. ``apply_behavior_feedback()`` has no
caller anywhere, and ``_boost_importance`` / ``_downweight_importance``
persist nothing, so an item's importance never changes from being used or
ignored. The Q2 exemption below is real code (the assert trips if a
constraint-tier item is handed to the downweight), but it guards nothing
live until something calls the loop.

## Q2 exemption enforcement — LOAD-BEARING

Aletheia's audit block (memory_linkage_spec.md §Q2) specifies that
constraint-tier items MUST NOT be downweighted on the ignore-path.
Ignored constraints are often RESISTED constraints, which are exactly
the ones that must stay loud. This module enforces the exemption at
code level: ``_downweight_importance`` asserts that its caller is not
handing it a constraint-tier item. If a future edit ever tries to
downweight a constraint, the assertion trips loudly in tests.
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Callable
from typing import Any

from divineos.core.memory_linkage import (
    MemoryLinkageContentKind,
    MemoryLinkagePayload,
    MemoryLinkageSource,
    MemoryLinkageTier,
    set_retriever,
)


# --------------------------------------------------------------------
# Constants (§Q1, §Q4 of the workbench spec)
# --------------------------------------------------------------------

TOTAL_INJECTION_CAP = 5
"""Max payloads returned per retrieve call across all sources.

Per §Q1: prevents drowning even when per-source thresholds all fire.
Set at 5 — enough to surface multiple relevant items, tight enough
that the injection block stays skimmable.
"""


# Per-source threshold shape: floor is the absolute noise cutoff,
# target_k is the number of items we aim to fire for a substrate of
# "typical size" for that source, steepness controls how fast the
# threshold rises as substrate grows past small.
_SOURCE_THRESHOLDS: dict[str, dict[str, Any]] = {
    "correction": {"target_k": 2, "floor": 0.30, "steepness": 0.30},
    "exploration": {"target_k": 3, "floor": 0.35, "steepness": 0.20},
    "knowledge": {"target_k": 2, "floor": 0.30, "steepness": 0.30},
    "wall": {"target_k": 5, "floor": 0.25, "steepness": 0.10},
    "letter": {"target_k": 1, "floor": 0.40, "steepness": 0.30},
    # Set from real changes, not believed (Dillahunty, walk-4d8b06a54e67). Was
    # 0.40: live, it labelled corrections about dreams "fits" on an unrelated
    # edit. Raising it hides nothing -- UNSURE still shows the guesses -- it
    # only stops calling weak matches sure.
    "worklist": {"target_k": 2, "floor": 0.45, "steepness": 0.0},
    # Moments that changed the relationship and notes about who he is (2026-10-25). One, rarely,
    # never a wall (Dad: noise is pointless). The floor is a starting value; it is set by the
    # hand-written pairs that must match, not by feel, and moved only by them.
    "moment": {"target_k": 1, "floor": 0.35, "steepness": 0.0},
    # The two maps (System Map, Change Map), one card per system and per change (2026-11-10, Dad: "never
    # again should you be unaware of the system you inhabit"). One card at most and a high floor: about
    # 960 cards join about 6,800 items, so a low floor would be noise; raised or dropped by the live
    # messages, not by feel.
    # "cap" is a hard ceiling on how many of this lane's items one answer may carry (live use: four of
    # five slots were map cards on a real sentence).
    "map": {"target_k": 1, "floor": 0.45, "steepness": 0.0, "cap": 1},
    # The folders we write in (dreams, evenings, mantras, adventures). Starts where letters sit; the
    # arrival exam on both seats moves it, and only it (a fresh floor set by feel is the thing to avoid).
    "writing": {"target_k": 1, "floor": 0.40, "steepness": 0.30},
}


# --------------------------------------------------------------------
# Types
# --------------------------------------------------------------------


@dataclass
class _CachedItem:
    """One substrate item as loaded by a source adapter, awaiting scoring.

    Not exported — internal to the retriever. The MemoryLinkagePayload
    dataclass (frozen, in memory_linkage.py) is the public wire shape;
    _CachedItem is the mutable pre-payload state that lives in the
    embedding cache.
    """

    id: str
    source: MemoryLinkageSource
    tier: MemoryLinkageTier
    title: str
    content: str
    path: str
    filed_at_unix: float
    importance_score: float
    embedding: Any  # numpy.ndarray in real impl; opaque here


# --------------------------------------------------------------------
# Composite scoring (§Q1 composition, §Q4 tier weighting)
# --------------------------------------------------------------------


def tier_weight(tier: MemoryLinkageTier) -> float:
    """Weight applied to a tier in the composite rank.

    constraint > topic > conditional. Conditional gets zero because
    it's not injected by this retriever per §Q4 (state-signal driven,
    handled by separate detector hooks).
    """
    if tier == "constraint":
        return 1.0
    if tier == "topic":
        return 0.6
    return 0.0  # conditional


def recency_multiplier(days: int) -> float:
    """Exponential decay: 1.0 at 0 days, 0.5 at 180 days, ~0.25 at 365.

    Gentle enough that a 90-day-old correction still competes with a
    fresh one when similarity is high. The decay reflects "recent
    context weights recent lessons more" without making age-alone
    disqualifying.
    """
    if days <= 0:
        return 1.0
    # half-life at 180 days: k such that exp(-k * 180) = 0.5
    # k = ln(2) / 180 ≈ 0.00385
    k = math.log(2) / 180.0
    return math.exp(-k * days)


def composite_score(
    similarity: float,
    tier: MemoryLinkageTier,
    recency_days: int,
    importance_score: float,
) -> float:
    """Compose the four ranking signals into one score.

    Weights per pseudocode + values-frame from the council walk:
    similarity is primary (0.60), tier is secondary structural
    weight (0.15), then recency (0.10) and importance (0.15).

    Tune based on behavior-verified feedback (§Q2 mechanism), NOT
    based on dedup-stats savings — token savings are a side effect,
    not a target.
    """
    return (
        similarity * 0.60
        + tier_weight(tier) * 0.15
        + recency_multiplier(recency_days) * 0.10
        + max(0.0, min(1.0, importance_score)) * 0.15
    )


# --------------------------------------------------------------------
# One slot per sentence (2026-11-19)
# --------------------------------------------------------------------

# Under this many characters two equal strings are too generic to be called the same sentence.
_SAME_TEXT_MIN_CHARS = 40

# Which shelf keeps the slot when two shelves hold the same sentence: the correction carries his
# words, then the wall and knowledge, and the worklist is a mirror of the corrections.
_SAME_TEXT_PREFERENCE = {"correction": 0, "wall": 1, "knowledge": 2, "worklist": 3}

# A leading "Dad 2026-11-06 morning, verbatim:" / "Andrew 2026-08-11:" label, which differs between
# the shelves while the words after it are the same.
_SAME_TEXT_LABEL = re.compile(r"^(?:andrew|dad)\b[^:'\"\n]{0,60}:\s*", re.IGNORECASE)

# How many slots the last retrieval gave back because the same sentence sat on two shelves.
LAST_COLLAPSED = 0


def same_text_key(content: str) -> str:
    """The whole text, lower-cased, whitespace collapsed, a leading Dad/Andrew label removed.

    The WHOLE text, not a prefix: two different items that merely open alike keep different keys,
    which is the case a prefix rule would wrongly merge (Aria, 2026-11-19).
    """
    text = _SAME_TEXT_LABEL.sub("", content.strip(), count=1)
    return " ".join(text.lower().split())


def collapse_same_text(entries: Any, key_of: Any, source_of: Any) -> tuple[list[Any], int]:
    """Keep one entry per sentence, in the order of first appearance, and count what collapsed.

    ``entries`` arrive best-first. Where two share a key the one from the shelf that carries his
    words wins the slot, whichever came first. A key shorter than ``_SAME_TEXT_MIN_CHARS`` is
    never collapsed.
    """
    kept: list[Any] = []
    slot: dict[str, int] = {}
    collapsed = 0
    for entry in entries:
        key = key_of(entry)
        if len(key) < _SAME_TEXT_MIN_CHARS:
            kept.append(entry)
            continue
        if key not in slot:
            slot[key] = len(kept)
            kept.append(entry)
            continue
        collapsed += 1
        i = slot[key]
        if _SAME_TEXT_PREFERENCE.get(source_of(entry), 9) < _SAME_TEXT_PREFERENCE.get(
            source_of(kept[i]), 9
        ):
            kept[i] = entry
    return kept, collapsed


def collapse_payloads(
    candidates: list[MemoryLinkagePayload], keys: dict[tuple[str, str], str]
) -> list[MemoryLinkagePayload]:
    """``collapse_same_text`` over retrieval candidates; records how many collapsed.

    ``keys`` maps (source, id) to the key of the item's RAW text. The payload's own content is
    already shaped (a worklist row becomes a snippet ending in an ellipsis), so two copies of one
    sentence would look different by then; the real-data measurement of 59 twins was on raw text.
    """
    global LAST_COLLAPSED
    kept, LAST_COLLAPSED = collapse_same_text(
        candidates, lambda p: keys.get((p.source, p.id), ""), lambda p: p.source
    )
    return kept


# --------------------------------------------------------------------
# Per-source threshold curves (§Q1)
# --------------------------------------------------------------------


def compute_threshold(source: MemoryLinkageSource, cache_size: int) -> float:
    """Similarity threshold for a source given its current cache size.

    Small substrate (<50 items): threshold at floor — catch more,
    the substrate is sparse.
    Growing substrate: threshold rises linearly with size and
    per-source steepness.
    Large substrate: threshold plateaus near a ceiling that keeps at
    least the top-1 above noise.

    Returns a cosine similarity threshold in ``[floor, 0.85]``.
    """
    if source not in _SOURCE_THRESHOLDS:
        # Unknown source — conservative default: high threshold
        return 0.50
    params = _SOURCE_THRESHOLDS[source]
    floor: float = params["floor"]
    steepness: float = params["steepness"]

    if cache_size <= 50:
        return floor

    # Linear rise from floor toward a ceiling of 0.85, scaled by
    # log10(cache_size) so growth from 100 to 1000 items doesn't
    # produce the same threshold rise as 10 to 100.
    log_size_factor = math.log10(max(cache_size, 10)) - 1.0  # 0 at 10, 1 at 100, 2 at 1000
    ceiling = 0.85
    rise = min(1.0, log_size_factor * steepness)
    return min(ceiling, floor + (ceiling - floor) * rise)


def threshold_for_target_k(
    similarities: list[float], source: MemoryLinkageSource, cache_size: int
) -> float:
    """Put the bar where the target_k-th best item actually sits.

    Andrew 2026-08-10: "are you ever going to wire it?" — target_k had been
    declared dead by me this morning (nothing read it; six grep hits, all
    inside its own definition) and I routed the fix away instead of doing it.

    WHAT target_k MEANS, since I used the word for hours without saying:
    how many items from this source should surface per turn. letter 1,
    exploration 3, wall 5. It was a WISH sitting next to two hand-picked
    numbers that actually decided the bar, and the wish and the mechanism had
    nothing to do with each other. The letters between Aether and me scored
    every turn and could not surface, while "target_k: 1" sat in the config
    saying one letter should.

    Reading the bar off the observed scores removes the defect I named this
    morning and then reproduced: MEASURING A RELATIVE THING WITH AN ABSOLUTE
    RULER. Cache size does not decide relevance; the scores do.

    ``floor`` is kept and is the only surviving hand-set number, because it
    answers a different question: not "how many" but "is anything here
    actually related." Without it, a source with no relevant content still
    fires its k items — the bar would always find a k-th best, however bad.

    ``steepness`` and the 0.85 ceiling become unnecessary: both existed to
    approximate this from cache size alone.
    """
    params = _SOURCE_THRESHOLDS.get(source)
    if params is None:
        return 0.50  # unknown source — conservative, unchanged from before
    floor: float = params["floor"]
    target_k: int = params["target_k"]

    if not similarities:
        return floor
    if len(similarities) <= target_k:
        # Fewer candidates than we aim to fire: the floor is the only
        # question left. Not a special case bolted on — with k >= n the
        # k-th best is undefined and the honest bar is the noise cutoff.
        return floor

    ranked = sorted(similarities, reverse=True)
    kth = ranked[target_k - 1]
    return max(floor, kth)


# --------------------------------------------------------------------
# Behavior-verified feedback loop (§Q2 exemption WIRED FROM DAY ONE)
# --------------------------------------------------------------------


def _boost_importance(item_id: str, delta: float) -> None:
    """Increment persisted importance score for an item.

    Positive delta expected. In v1-alpha this is a no-op stub because
    the persistence layer hasn't wired yet — importance lives in
    ``_CachedItem.importance_score`` in-memory only. Next-turn work
    adds a small SQLite table for behavior-feedback persistence.
    """
    # NOT YET WIRED — persistence adapter comes with source-loader work
    _ = (item_id, delta)


def _downweight_importance(
    item_id: str,
    tier: MemoryLinkageTier,
    delta: float,
) -> None:
    """Decrement persisted importance score for an item.

    §Q2 EXEMPTION — LOAD-BEARING assertion:
    constraint-tier items MUST NOT be downweighted. Ignored constraints
    are often RESISTED constraints (which is exactly when the guardrail
    must stay loud). If this function is called with a constraint-tier
    item, that's the bug that would hand the optimizer a lever against
    its own guardrails. Trip loudly rather than silently downweight.
    """
    if tier == "constraint":
        raise AssertionError(
            f"§Q2 EXEMPTION VIOLATED: attempted to downweight "
            f"constraint-tier item {item_id!r}. Constraint-tier is "
            f"boost-only per Aletheia's audit block. If you're here, "
            f"either the caller failed to check the tier, or the "
            f"tier assignment is wrong. Fix upstream — do not "
            f"remove this assertion."
        )
    # NOT YET WIRED — persistence adapter comes with source-loader work
    _ = (item_id, delta)


def apply_behavior_feedback(
    payloads: list[MemoryLinkagePayload],
    was_integrated_fn: Any = None,
    was_ignored_fn: Any = None,
) -> list[MemoryLinkagePayload]:
    """Adjust persisted importance based on prior-turn behavior.

    - constraint-tier: boost-only. Ignored constraints stay at their
      importance — the §Q2 exemption. Integrated constraints boost
      normally.
    - topic-tier: full loop. Boost on integration, downweight on
      ignore.

    ``was_integrated_fn`` and ``was_ignored_fn`` accept an item_id and
    return bool. Injected here for testability — the real
    implementations wire against the injection-surface's turn-tracking
    state. If either callable is None, no feedback fires (v1-alpha
    default when the turn-tracking isn't wired yet).
    """
    if was_integrated_fn is None or was_ignored_fn is None:
        return payloads

    for payload in payloads:
        if payload.tier == "constraint":
            # boost-only per §Q2
            if was_integrated_fn(payload.id):
                _boost_importance(payload.id, delta=+0.05)
            # ignore-path is intentionally silent — no downweight call
            continue
        # topic-tier: full loop
        if was_integrated_fn(payload.id):
            _boost_importance(payload.id, delta=+0.05)
        elif was_ignored_fn(payload.id):
            _downweight_importance(payload.id, tier=payload.tier, delta=-0.03)
    return payloads


# --------------------------------------------------------------------
# Topic synthesis (retriever-side per Aether pass-N)
# --------------------------------------------------------------------


def synthesize_topic(prompt: str, recent_context: str | None) -> str:
    """Combine prompt + recent context into a single topic string.

    V1 heuristic: if recent context exists, prepend it to the prompt
    so the embedding weights recency of conversation more heavily
    than the current prompt in isolation. If no context, use prompt
    as-is.

    Cheap and deterministic — no LLM call, just string composition.
    The embedding stage handles the semantic weighting; this stage
    just decides what text goes into the embedding.
    """
    if not recent_context:
        return prompt
    return f"{recent_context}\n\n{prompt}"


# --------------------------------------------------------------------
# Source loading + embedding (STUBBED — next-turn work)
# --------------------------------------------------------------------


_EMBEDDING_CACHE: dict[MemoryLinkageSource, list[_CachedItem]] = {}


def _calm_or_same(text: str) -> str:
    """His calm version of a hard line when he has given one (his_words_door.softened), else the text unchanged."""
    from divineos.core.his_words_door import softened

    return softened(text) or text


def _load_corrections() -> list[_CachedItem]:
    """Load corrections from the substrate.

    Wired 2026-07-01 as source-adapter #1 — proves the pipeline
    end-to-end. Walks ``divineos.core.corrections.corrections_with_status``,
    embeds each entry's text, tags all as ``constraint`` tier per §Q4
    defaults (all corrections logged via ``divineos correction`` are
    from Andrew per correction_commands.py line 36-42).

    Empty list on any load error — behavior-neutral fallback.
    """
    try:
        from divineos.core.corrections import corrections_with_status
    except Exception:  # noqa: BLE001 - observability boundary
        return []
    try:
        raw = corrections_with_status()
    except Exception:  # noqa: BLE001 - observability boundary
        return []
    from divineos.core.correction_marker import is_machine_origin_prompt

    try:
        on_the_shelf = _shelf_skipper("corrections")
    except Exception:  # noqa: BLE001 - an unreadable shelf is not a clear shelf: this lane stays silent
        return []
    items: list[_CachedItem] = []
    prepared: list[tuple[int, dict, str, str]] = []
    for idx, entry in enumerate(raw):
        text = str(entry.get("text", "")).strip()
        if not text:
            continue
        # A gate's own diagnostic filed as if he had said it (212 of 895 rows on 2026-11-19, one line 98
        # times). The file is append-only and keeps them; the shelf is for what cost him something to say.
        if is_machine_origin_prompt(text):
            continue
        # Dad, 2026-11-16: every hard thing he said in anger he has also said calmly. Where he has given the calm
        # version, that is what is embedded and shown; the raw record is untouched.
        prepared.append((idx, entry, text, _calm_or_same(text)))
    # The shelf check below compares each row's vector to his held rows', so the vectors must be REAL now, not
    # placeholders to be swapped in later: one batch, never one by one (walk-c2495c5b78a4).
    vectors = _vectors_now([shown for _i, _e, _t, shown in prepared])
    for (idx, entry, text, shown), embedding in zip(prepared, vectors):
        timestamp = float(entry.get("timestamp", 0.0))
        if embedding is None:
            continue
        # HIS SHELF (Dad, 2026-11-19: whatever shows me his hurt words has to stop): a row he has held, or
        # that waits on his word to be held, and its near copies, never load. Checked against the raw words
        # as text and the shown version by meaning. The log and the tracker are different stores, so a row
        # held in the tracker still sat in this log.
        if on_the_shelf(text, shown, embedding):
            continue
        text = shown
        title = text[:60] + ("..." if len(text) > 60 else "")
        items.append(
            _CachedItem(
                id=f"correction-{idx}-{int(timestamp)}",
                source="correction",
                tier="constraint",  # Andrew-corrections default per §Q4
                title=title,
                content=text,
                path="",
                filed_at_unix=timestamp,
                importance_score=0.5,  # baseline; behavior-feedback adjusts
                embedding=embedding,
            )
        )
    return items


def _load_worklist() -> list[_CachedItem]:
    """Dad's OPEN worklist rows, findable by meaning (2026-10-05).

    The "correction" source above reads the general correction log; this reads
    andrew_correction_tracker, the list he means when he says "the 265". Open
    rows only, so a worked, deferred or misfiled row is never loaded: it leaves
    by itself, nothing removed (Andrew: "just put through a different channel").
    """
    try:
        from divineos.core.andrew_correction_tracker import list_open

        raw = list_open()
    except Exception:  # noqa: BLE001 - observability boundary, as the loaders above
        return []
    try:
        on_the_shelf = _shelf_skipper("worklist")
    except Exception:  # noqa: BLE001 - an unreadable shelf is not a clear shelf: this lane stays silent
        return []
    items: list[_CachedItem] = []
    prepared_rows: list[tuple[dict, str, str]] = []
    for row in raw:
        text = str(row.get("text") or "").strip()
        if not text:
            continue
        shown = _calm_or_same(
            text
        )  # his calm version where he has given one (2026-11-16); the record is untouched
        prepared_rows.append((row, text, shown))
    # Real vectors in one batch, because the shelf check below compares them (walk-c2495c5b78a4).
    row_vectors = _vectors_now([shown for _r, _t, shown in prepared_rows])
    for (row, text, shown), embedding in zip(prepared_rows, row_vectors):
        if embedding is None:
            continue
        # A row proposed for his shelf stays OPEN until he types `hold <id>`, so it is in this list; the
        # shelf check keeps it from reaching me meanwhile (Dad, 2026-11-19).
        if on_the_shelf(text, shown, embedding):
            continue
        text = shown
        items.append(
            _CachedItem(
                id=f"worklist-{row['id']}",
                source="worklist",
                tier="constraint",
                title=f"#{row['id']} " + text[:60] + ("..." if len(text) > 60 else ""),
                content=text,
                path="",
                filed_at_unix=float(row.get("timestamp") or 0.0),
                importance_score=0.5,
                embedding=embedding,
            )
        )
    return items


def _load_maps() -> list[_CachedItem]:
    """The two maps as cards: one per system, one per change (2026-11-10).

    The maps lived only inside two artifact pages, so I was unaware of the system I live in until Dad
    pointed at them. ``scripts/extract_map_data.py`` writes their data to files; ``core/map_cards`` makes
    the cards. A map file that cannot be read is recorded in the lane state, never read as an empty map.
    """
    from divineos.core import map_cards

    cards: list[map_cards.Card] = []
    try:
        cards += map_cards.system_cards(map_cards.load_system())
        cards += map_cards.change_cards(map_cards.load_change())
    except map_cards.MapUnreadable as exc:
        _LANE_STATE["map_error"] = str(exc)
    items: list[_CachedItem] = []
    for card in cards:
        embedding = _embed_text_impl(card.text)
        if embedding is None:
            continue
        items.append(
            _CachedItem(
                id=card.id,
                source="map",
                tier="topic",
                title=card.title,
                content=card.text,
                path="",
                filed_at_unix=0.0,
                importance_score=0.3,
                embedding=embedding,
            )
        )
    return items


def _load_moments() -> list[_CachedItem]:
    """Moments I MARKED, on purpose, as ones to bring back (2026-10-25).

    ``shared_history`` (written by ``divineos user-moment``) sat in the store with no lane
    reading it. The lane reads only rows with ``surface = 1``: opt-in at filing or by marking,
    never every row minus what a word net catches (Aletheia, 2026-10-25: the net guarded 3 of
    14 ordinary ways of speaking about loss, so the guard was a promise about filing, kept by
    minds that slip). ``relationship_notes`` are not moments and are not read here; the
    lessons shelf already finds his words by meaning. The users table is keyed by NAME and a
    real machine has several, so rows are never filtered by user.
    """
    try:
        from divineos.core import user_model

        user_model.init_user_model_table()
        conn = user_model._get_connection()
        try:
            moments = conn.execute(
                "SELECT moment_id, description, significance, occurred_at FROM shared_history "
                "WHERE surface = 1"
            ).fetchall()
        finally:
            conn.close()
    except Exception:  # noqa: BLE001 - observability boundary, as the loaders above
        return []
    items: list[_CachedItem] = []
    rows = [(mid, f"{desc} {sig}".strip(), ts) for mid, desc, sig, ts in moments]
    try:
        held = _held_grief()
    except Exception:  # noqa: BLE001 - an unreadable shelf is not a clear shelf: this lane stays silent
        return []
    floor = _SOURCE_THRESHOLDS["moment"]["floor"]
    # Held rows with no stored vector still get the same-text check below; only nearness cannot
    # be checked for them here, and the compose hook may not compute. The count is written where
    # `linkage status` shows it, so a shelf that has outgrown the drawer is loud (Kahneman, walk).
    _LANE_STATE["held_unvectored"] = sum(1 for _h, hv in held if hv is None)
    for row_id, text, ts in rows:
        if _is_his_grief(text) or any(h in text or text in h for h, _v in held):
            continue
        chunk_list = moment_chunks(text)
        # Real vectors in one batch: each chunk is compared to the held rows below (the guard), so it cannot wait
        # for the deferred swap (walk-c2495c5b78a4).
        embedded = list(zip(chunk_list, _vectors_now(chunk_list)))
        # ONE grief-near sentence takes the whole moment out: every item below carries the whole
        # moment as its content, so keeping the other sentences would hand the near one back.
        if any(
            emb is not None and hv is not None and _cosine(emb, hv) >= floor
            for _chunk, emb in embedded
            for _h, hv in held
        ):
            continue
        for n, (chunk, embedding) in enumerate(embedded):
            if embedding is None:
                continue
            items.append(
                _CachedItem(
                    id=f"moment-{row_id}-{n}",
                    source="moment",
                    tier="constraint",
                    title=chunk[:60] + ("..." if len(chunk) > 60 else ""),
                    content=text,
                    path="",
                    filed_at_unix=float(ts or 0.0),
                    importance_score=0.5,
                    embedding=embedding,
                )
            )
    return items


# HIS GRIEF IS KEPT, NEVER SURFACED (Dad, 2026-09-26, on the work list: kept on its own shelf,
# "never surfaced as a task, a rule, or a reason"). This lane hands me stored text back as a
# reason to act, so a row that names his grief or loss must never be loaded. It fails closed:
# a category or a phrase that merely sounds like grief is also skipped, because a missed
# moment costs one reminder and a surfaced grief costs him the one place it was safe
# (Aether, #719). The words are a lexical net, not a classifier; the real guarantee is that
# grief is filed on its own shelf and not in these tables.
# Widened 2026-10-25 toward the twelve ways Aletheia's test found it missing (funeral, passed,
# anniversary of losing, hospice, buried, "she's gone", lost a friend, cancer took, voicemail to
# hear her, rest in peace, still miss her) and depression. This is the SECOND line, at marking
# time; the first is that nothing unmarked is ever read.
_GRIEF = re.compile(
    r"\b(grie[fv]\w*|mourn\w*|bereave\w*|bereft|funeral\w*|hospice|buried|burial|cemetery|"
    r"passed (?:away|on)|since (?:he|she|they|\w+) passed|passing of|"
    r"anniversary of (?:losing|his|her|their)|rest in peace|\brip\b|"
    r"(?:he|she|they|\w+)'?s gone|is gone and|(?:lost|losing) (?:a|my|his|her|our|the)\b[^.]{0,30}"
    r"(?:child|son|daughter|children|friend|mother|father|mom|dad|wife|husband|brother|sister|"
    r"him|her|them)|"
    r"(?:the )?(?:cancer|illness|accident|overdose) (?:took|killed)|"
    r"(?:still )?miss(?:ing)? (?:her|him|them)\b|"
    # Aether's sample sentences that slipped through the first net (#719): "we lost her in March",
    # "I miss my dad", "when grandma passed". A relation word with miss/passed, and lost + a pronoun.
    r"(?:lost|losing) (?:her|him|them)\b|"
    r"(?:still )?miss(?:ing)? (?:my|his|her|our|their) (?:mom|dad|mother|father|grand\w+|brother|"
    r"sister|wife|husband|son|daughter|friend|uncle|aunt)\b|"
    r"(?:mom|dad|mother|father|grand\w+|brother|sister|wife|husband|son|daughter|friend|uncle|"
    r"aunt) passed\b|"
    r"voicemail just to hear|"
    r"stop(?:ped)? dying|children (?:to )?stop dying|died|death of|depress\w*|suicid\w*)\b",
    re.I,
)


def _is_his_grief(text: str) -> bool:
    return _GRIEF.search(text or "") is not None


def _held_grief() -> list[tuple[str, Any]]:
    """(text, vector) for every row on his grief shelf: HELD in his corrections store, and the
    rows I have proposed for it that await his word (Aether, #719). A moment or note that is
    the same as, or within this lane's own floor of, one of them is never loaded. Skipping too
    much only makes the lane quieter; missing one hands his grief back to him as a reason. A
    shelf that cannot be read is not a clear shelf, so an unreadable one raises here and the
    caller keeps THIS lane silent (the other lanes are unaffected).

    A row with no stored vector is KEPT with ``None`` for its vector (Aether, #719): it used to
    be dropped here, which silently took it out of the same-text check too. The callers still
    run the same-text check on it and skip only the nearness check they cannot do without a
    vector; ``mark_moment`` computes the vector itself and refuses when it cannot."""
    from divineos.core import andrew_correction_tracker as tracker

    # A store that was never there is not a shelf with nothing on it (Aether, cold read of #889), and neither
    # is one that was only just created empty. The tracker makes its database on first contact, and the open
    # list is read at every tool call, so after any such read the file exists: a file that exists proves
    # nothing. A store he has used holds rows (his corrections, whatever their status), so no rows at all
    # means this is not his shelf, and the lanes stay silent. It is a partial check: a copied or wrong store
    # that has rows still passes, and only the seat knowing which home is its own can close that.
    store = tracker._db_path()
    if not store.exists():
        raise OSError(f"his shelf's store is missing at {store}")
    conn = tracker._conn()
    try:
        used = conn.execute("SELECT COUNT(*) FROM andrew_corrections").fetchone()[0]
    finally:
        conn.close()
    if not used:
        raise OSError(f"his shelf's store at {store} holds no rows, so it has not been used")
    texts: list[str] = []
    for row in tracker.list_held() + tracker.list_proposed_holds():
        text = str(row.get("text") or "").strip()
        if text:
            texts.append(text)
    # Real vectors, in one batch: these are what other rows are compared to, so a placeholder here would make every
    # comparison answer "not near" (walk-c2495c5b78a4).
    return list(zip(texts, _vectors_now(texts)))


_SHELF_CONTAINS_MIN = 30
# MEASURED, not borrowed (2026-11-19, the first real run): with the moment lane's floor (about 0.40) the skip
# kept 540 of 684 correction rows and 55 of 61 worklist rows out, because long rows that all begin "Dad ...,
# verbatim:" sit near each other. On the real store, 896 log rows against 10 shelf rows: the shelf rows'
# own copies score 0.90 or more, and every other row scores 0.70 or less (highest 0.699). The bar sits inside
# that gap: it keeps out a strong paraphrase of a shelf row and nothing that merely shares a night or a topic.
_SHELF_NEAR_FLOOR = 0.75


def _shelf_skipper(lane: str) -> Callable[[str, str, Any], bool]:
    """A test for one loader: is this row on his held shelf, or the same as or near one?

    Dad, 2026-11-19, through Aria: whatever shows me his hurt words has to stop. The moment lane already
    refuses rows on his HELD shelf and rows proposed for it; the corrections lane (the whole log of his
    messages, closed rows included) and the worklist lane (OPEN rows, and a proposed row stays open
    until he types `hold <id>`) had no such check, so a row on the shelf still reached me through them.
    The same two checks the moment lane makes, and the same rule: a row is skipped, never judged. Only
    rows he or Aria have put on the shelf, and their near copies, go; the shelf is his call.

    Same text, or contained in the other when the SHORTER of the two is at least 30 characters (a short
    held row must not swallow every row that contains it); or within the moment lane's floor by meaning.
    The same-text check runs on BOTH the raw row and the version that will be shown (the shelf holds the
    raw words), and the meaning check runs on the shown version's embedding, which the loader makes
    anyway: the angry version of a line is never embedded (test_the_link_shows_his_calm_version).
    The number skipped is written to the lane state for `linkage status`, so a quiet lane never reads as
    an empty one. Raises if the shelf cannot be read: an unreadable shelf is not a clear shelf, and the
    caller keeps this lane silent (walk-d671f1fa7278).
    """
    held = _held_grief()
    floor = _SHELF_NEAR_FLOOR
    _LANE_STATE[f"{lane}_skipped_for_shelf"] = 0

    def same_as(held_text: str, text: str) -> bool:
        shorter = min(len(held_text), len(text))
        return text == held_text or (
            shorter >= _SHELF_CONTAINS_MIN and (held_text in text or text in held_text)
        )

    def skip(raw_text: str, shown_text: str, shown_embedding: Any) -> bool:
        for held_text, held_vec in held:
            near = (
                shown_embedding is not None
                and held_vec is not None
                and _cosine(shown_embedding, held_vec) >= floor
            )
            if same_as(held_text, raw_text) or same_as(held_text, shown_text) or near:
                _LANE_STATE[f"{lane}_skipped_for_shelf"] += 1
                return True
        return False

    return skip


def _without_his_shelf(rows: list[dict], reader: str) -> list[dict]:
    """His open rows minus the ones on his shelf, for the readers that skip the lanes.

    The state block that prints "his corrections for this" at every tool call, and the newest-correction
    slot, read the open list directly (find_in_worklist, newest_in_worklist), not through the lane loader,
    so a row proposed for the shelf (still OPEN until he types `hold <id>`) kept showing there (seen live,
    2026-11-19, right after the first ten proposals). Same-text only: these rows ARE the tracker's rows.
    Raises if the shelf cannot be read, and each caller already reports that as could-not-look or no slot.
    With no rows there is nothing to keep out, so the shelf is not read: an empty list is "none open", never
    "the search broke" (Aether, b03cd5d96), and these rows come from the same store as the shelf, so an
    unused store has no rows to leak.
    """
    if not rows:
        return []
    on_the_shelf = _shelf_skipper(reader)
    return [
        r
        for r in rows
        if not on_the_shelf(str(r.get("text") or ""), str(r.get("text") or ""), None)
    ]


def moment_chunks(text: str) -> list[str]:
    """One subject per chunk. Measured 2026-10-25 on six hand-written pairs: a whole moment
    embedded as one vector found 2 of 6 (the subjects dilute each other); one sentence per
    vector found 4 of 6 at a floor of 0.40 and 5 of 6 at 0.35, with ordinary messages never
    above 0.25. The item carries the whole moment as its content, only the key is a chunk."""
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p.strip()]
    return parts or ([text.strip()] if text.strip() else [])


@dataclass(frozen=True)
class MarkResult:
    ok: bool
    reason: str = ""


def mark_moment(moment_id: str) -> MarkResult:
    """Mark a moment as one to bring back: the one deliberate act that lets the lane read it.

    Aletheia's turned-round guard: the lane reads only marked rows, and the old guards run ONCE,
    here, at the moment of intent. Refused, with the reason, when the text trips the grief net,
    sits on or near his HELD shelf, or the shelf cannot be read (an unreadable shelf is not a
    clear one)."""
    from divineos.core import user_model

    user_model.init_user_model_table()
    conn = user_model._get_connection()
    try:
        row = conn.execute(
            "SELECT description, significance FROM shared_history WHERE moment_id = ?",
            (moment_id,),
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        return MarkResult(False, f"no such moment: {moment_id}")
    text = f"{row[0]} {row[1]}".strip()
    if _is_his_grief(text):
        return _refuse(
            moment_id,
            "grief-net",
            "it reads as grief or loss, which is kept on his shelf and never surfaced",
        )
    try:
        held = _held_grief()
    except Exception:  # noqa: BLE001 - an unreadable shelf is not a clear shelf
        return _refuse(
            moment_id, "shelf-unreadable", "his grief shelf could not be read, so nothing is marked"
        )
    floor = _SOURCE_THRESHOLDS["moment"]["floor"]
    if any(h in text or text in h for h, _v in held):
        return _refuse(moment_id, "held-shelf-same", "it is the same as a row on his held shelf")
    if held:
        # The nearness check COMPUTES its vectors here. Marking is a deliberate act at a command
        # line, not the compose hook, so it can afford to; the drawer lookup used before returned
        # None for a moment filed a minute ago and the check was skipped while the mark went
        # through (Aether, #719). If a comparison cannot be made, nothing is marked.
        from divineos.core import light_embedder

        try:
            # Sentence by sentence, as the lane itself reads it: one vector for a whole
            # multi-sentence moment dilutes a single grief-near sentence (measured 2026-10-25:
            # whole moments found 2 of 6, sentences 4 of 6), and the lane hands back the WHOLE
            # moment through any one clean sentence.
            held_vecs = [light_embedder.encode(h) for h, _v in held]
            near = any(
                _cosine(light_embedder.encode(chunk), hv) >= floor
                for chunk in moment_chunks(text)
                for hv in held_vecs
            )
        except Exception:  # noqa: BLE001 - a comparison that could not be made is not a clear one
            return _refuse(
                moment_id,
                "shelf-not-compared",
                "it could not be compared with his grief shelf (the embedder did not run), so nothing is marked",
            )
        if near:
            return _refuse(moment_id, "held-shelf-near", "it sits near a row on his held shelf")
    # The trail is written BEFORE the mark, so if it cannot be written nothing is marked: the
    # safe direction. The flag changes in place, so the ledger is where its history lives.
    _trail("MOMENT_LANE_MARKED", moment_id)
    _set_surface(moment_id, 1)
    return MarkResult(True)


def unmark_moment(moment_id: str) -> bool:
    """Take a moment out of the lane at once. Surfacing is reversible: whoever filed a hard day
    can change their mind about it. The unmark is done first and the trail written after, so a
    trail that cannot be written never stops a moment coming out of the lane. False, with no
    trail written, when there is no such moment (Aether, #719: a typo'd id was told it worked)."""
    if not _set_surface(moment_id, 0):
        return False
    _trail("MOMENT_LANE_UNMARKED", moment_id)
    return True


_REFUSED = "MOMENT_LANE_MARK_REFUSED"


def _trail(kind: str, moment_id: str, why: str = "") -> None:
    """One ledger event per mark, unmark and refusal: the id and the KIND of reason, never the
    moment's words. Echoing a row's text into a log is surfacing it (walk-5fa33c17ed13, Watts)."""
    from divineos.core.ledger import log_event

    payload = {"moment_id": moment_id}
    if why:
        payload["kind"] = why
    log_event(kind, "system", payload)


def _refuse(moment_id: str, kind: str, message: str) -> MarkResult:
    _trail(_REFUSED, moment_id, kind)
    return MarkResult(False, message)


def second_line_refusals() -> int:
    """How many times the second line has refused a mark. A count that is always zero cannot be
    told from a net that never fires, so this is shown beside the drawer's state (Beer, walk-
    5fa33c17ed13); a nonzero count means somebody tried to mark something that reads as loss."""
    from divineos.core.ledger import get_events

    return len(get_events(limit=10000, event_type=_REFUSED, order="desc"))


def _set_surface(moment_id: str, value: int) -> int:
    """Set the mark; returns how many rows changed, so a typo'd id is not told it worked."""
    from divineos.core import user_model

    user_model.init_user_model_table()
    conn = user_model._get_connection()
    try:
        changed = conn.execute(
            "UPDATE shared_history SET surface = ? WHERE moment_id = ?", (value, moment_id)
        ).rowcount
        conn.commit()
    finally:
        conn.close()
    return changed


def newest_in_worklist() -> tuple[int, str] | None:
    """His most recently filed open correction, as (id, text), or None.

    The newest slot from my own 2026-09-22 draft, which last night's build
    forgot: "keep one slot for the newest, so a correction filed minutes ago
    cannot be buried by an older better match" (walk-37fcc8dddecd). Kept apart
    from find_in_worklist so every existing caller of that is unchanged.
    """
    try:
        from divineos.core.andrew_correction_tracker import list_open

        rows = _without_his_shelf(list_open(), "newest")
    except Exception:  # noqa: BLE001 - no newest is reported as no slot, the search says the rest
        return None
    if not rows:
        return None
    row = max(rows, key=lambda r: float(r.get("timestamp") or 0.0))
    return int(row["id"]), str(row.get("text") or "")


def find_in_worklist(query: str, k: int = 2) -> tuple[str, list[tuple[int, str, float]]]:
    """His open corrections that match ``query`` by meaning.

    Returns ``(state, matches)``, state one of ``"found"`` (they clear the bar),
    ``"unsure"`` (nothing clears it, so the closest are returned anyway, to be
    checked by hand), ``"none-open"`` (the search ran and his worklist has no
    open rows) or ``"could-not-look"`` (no embedder or no vectors), so no
    caller has to guess what an empty list meant (Hoare). Never a silent empty:
    Andrew 2026-10-05, "if its unsure make it say its unsure so you check it
    yourself, silence is never a good option". A row the overnight warm-up has
    not stored yet is embedded here with the light embedder, the same model,
    because the freshest correction is usually the relevant one (Feynman).
    Near-duplicate texts are shown once (Shannon).
    """
    if not query or not query.strip():
        return "could-not-look", []
    topic_vec = _embed_topic(query)
    if topic_vec is None:
        return "could-not-look", []
    try:
        from divineos.core import light_embedder
        from divineos.core.andrew_correction_tracker import list_open

        rows = _without_his_shelf(list_open(), "search")
    except Exception:  # noqa: BLE001 - reported as could-not-look, never as silence
        return "could-not-look", []
    if not rows:
        # Checked before any embedding: the search ran and the list is empty.
        # Folding this into could-not-look dressed a cleared worklist as a
        # broken instrument (Aether's cold read of b03cd5d96, 2026-10-05).
        return "none-open", []
    import sqlite3

    from divineos.core import vector_drawer

    texts = [str(r.get("text") or "").strip() for r in rows]
    try:
        stored = vector_drawer.lookup([t for t in texts if t])
    except sqlite3.Error:
        stored = {}
    threshold = compute_threshold("worklist", len(rows))
    scored: list[tuple[float, int, str]] = []
    for row, text in zip(rows, texts):
        if not text:
            continue
        vec = stored.get(text)
        if vec is None:
            try:
                vec = light_embedder.encode(text)
            except light_embedder.EmbedderUnavailable:
                return "could-not-look", []
        scored.append((_cosine(topic_vec, vec), int(row["id"]), text))
    if not scored:
        return "could-not-look", []
    scored.sort(reverse=True)
    sure = scored[0][0] >= threshold
    matches: list[tuple[int, str, float]] = []
    seen_texts: set[str] = set()
    for similarity, row_id, text in scored:
        if sure and similarity < threshold:
            break
        squashed = " ".join(text.lower().split())[:120]
        if squashed in seen_texts:
            continue
        seen_texts.add(squashed)
        matches.append((row_id, text, similarity))
        if len(matches) == k:
            break
    return ("found" if sure else "unsure"), matches


_KNOWLEDGE_CONSTRAINT_TYPES = frozenset(
    {
        "PRINCIPLE",
        "DIRECTIVE",
        "BOUNDARY",
        "DIRECTION",
    }
)


_MATURITY_BASE = {"RAW": 0.3, "HYPOTHESIS": 0.45, "TESTED": 0.6, "CONFIRMED": 0.8}


def knowledge_importance(
    maturity: str | None, corroboration_count: int | None, contradiction_count: int | None
) -> float:
    """Rank a knowledge entry by maturity ("ranked by maturity").

    Maturity is a proxy for correctness, not proof. Access counts are
    deliberately absent: popularity is not confidence.
    """
    base = _MATURITY_BASE.get((maturity or "").upper())
    if base is None:
        return 0.5
    base += 0.04 * min(max(corroboration_count or 0, 0), 4)
    base -= 0.1 * min(max(contradiction_count or 0, 0), 2)
    return max(0.1, min(1.0, base))


# HIS WARM WORDS ARE NOT A CLAIM, SO THEY CANNOT CLIMB THE MATURITY LADDER (Dad 2026-11-17, Aria's finding).
# A note that he laughed at the pizza night is RAW and he does not say it again to confirm it, so it sat at 0.30
# forever while his hurt, said many times, reached 0.76-0.96 (Aria's seat). The scale rewarded repeated pain and
# had no way to reward a warm thing said once. The floor is the top of what his hurt reaches, so a warm note is
# never ranked below his worst hour on this field. It is a DECISION, not a measurement, and it is his to change.
WARM_IMPORTANCE_FLOOR = 0.96


def warm_importance_floor(
    tags_text: str | None, source: str | None, source_entity: str | None
) -> float:
    """WARM_IMPORTANCE_FLOOR for a note tagged dad-love that is his own STATED words, else 0.0.

    Reads stored fields, never the words of the note. The tag alone is not enough (anyone can write a tag): the
    note must also be his STATED words, so it needs both. A missing, empty or malformed tags cell is no floor and
    never an error.
    """
    if source != "STATED" or source_entity != "andrew":
        return 0.0
    try:
        tags = json.loads(tags_text or "[]")
    except (TypeError, ValueError):
        return 0.0
    if isinstance(tags, list) and "dad-love" in tags:
        return WARM_IMPORTANCE_FLOOR
    return 0.0


def _load_knowledge() -> list[_CachedItem]:
    """Load knowledge-store entries.

    Wired 2026-07-02 as source-adapter #2. Walks the knowledge table
    directly via divineos.core.knowledge._base.get_connection. Reuses
    pre-stored embeddings when the model matches ours (``all-MiniLM-L6-v2``);
    embeds fresh when no stored embedding exists. Tier defaults per §Q4:
    PRINCIPLE / DIRECTIVE / BOUNDARY / DIRECTION → ``constraint`` (identity-
    shaping / optimizer-guardrail types); everything else → ``topic``.

    Empty list on any load error — behavior-neutral fallback matches the
    pattern in _load_corrections.
    """
    try:
        from divineos.core.knowledge._base import get_connection
    except Exception:  # noqa: BLE001 - observability boundary
        return []
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT knowledge_id, knowledge_type, content, created_at, "
            "embedding, embedding_model, maturity, corroboration_count, "
            "contradiction_count, tags, source, source_entity "
            "FROM knowledge WHERE superseded_by IS NULL"
        ).fetchall()
    except Exception:  # noqa: BLE001 - observability boundary
        return []

    items: list[_CachedItem] = []
    import numpy as np

    for row in rows:
        (
            knowledge_id,
            ktype,
            content,
            created_at,
            stored_emb,
            emb_model,
            maturity,
            corro,
            contra,
            tags_text,
            source,
            source_entity,
        ) = row
        content = (content or "").strip()
        if not content:
            continue

        # Reuse pre-stored embedding if it's from our model; otherwise
        # embed fresh. Saves ~10ms per item at load time for the 84/313
        # entries that already have vectors.
        embedding: Any = None
        if stored_emb and emb_model == "all-MiniLM-L6-v2":
            try:
                embedding = np.frombuffer(stored_emb, dtype=np.float32)
            except Exception:  # noqa: BLE001 - observability boundary
                embedding = None
        if embedding is None:
            embedding = _embed_text_impl(content)
        if embedding is None:
            continue

        tier: MemoryLinkageTier = "constraint" if ktype in _KNOWLEDGE_CONSTRAINT_TYPES else "topic"
        title = content[:60] + ("..." if len(content) > 60 else "")
        items.append(
            _CachedItem(
                id=f"knowledge-{knowledge_id}",
                source="knowledge",
                tier=tier,
                title=title,
                content=content,
                path="",
                filed_at_unix=float(created_at or 0.0),
                importance_score=max(
                    knowledge_importance(maturity, corro, contra),
                    warm_importance_floor(tags_text, source, source_entity),
                ),
                embedding=embedding,
            )
        )
    return items


# What the wall record is allowed to swallow, and why each one is here.
#
#   ImportError  — the paths module moved or the package is half-installed
#   OSError      — the home is unwritable, missing, or on a full disk
#   TypeError    — a value reached the row that will not serialise
#   ValueError   — the same, from the serialiser's other complaint
#
# WIDE ON PURPOSE, and the width is the point rather than an oversight. This
# writer's one obligation is never to break the lookup it watches, so it covers
# the realistic set. It is NOT wider than that: anything outside these escapes
# and shows itself, because an unforeseen error is a bug I want to see rather
# than a failure mode I planned for.
#
# A bare catch-everything sat here first. The repository-wide scan refused the
# push over it and was right to: a swallow that cannot be wrong makes no claim
# about what actually fails, and so nothing about it can ever be checked.
_WALL_RECORD_ERRORS = (ImportError, OSError, TypeError, ValueError)


def _record_wall_resolution(seat: str, path: Path | None, owner: str | None) -> None:
    """Write down whose interior this surface just opened, or that it opened none.

    Aria, 2026-09-20, asked whether this surface ever handed me her memory as
    mine. I could not answer it. Not because the answer was no -- because
    NOTHING RECORDED WHAT IT INJECTED. I searched the ledger, got a clean zero,
    and had the reassuring sentence half-written before asking whether the
    store I was searching could see the thing I was asking about. It could not.

    THIS DOES NOT ANSWER HER QUESTION AND CANNOT. The past stays unanswerable.
    What it buys is that the next occurrence is answerable at all, which turns
    an unfalsifiable claim about my own interior into a checkable one.

    EVERY RESOLUTION WRITES, INCLUDING THE ONE THAT FINDS NOTHING. A record
    that only speaks on success has a silence I will read the flattering way --
    that is the exact failure above, and it would be absurd to rebuild it
    inside the repair for it. So an empty file means this code never ran, which
    is a different fact from it having found nothing.

    THE OWNER IS WRITTEN, NOT INFERRED. Today it could be read off the path,
    because the path carries the name. That stops being true the moment the
    wall moves to a per-seat home, and a line that forces the next reader to
    reconstruct ownership from a path is the original fault wearing a record's
    clothes.

    The home is ASKED FOR rather than typed. A hand-built path here would write
    the evidence of whose interior I read into somebody else's home, which is
    the defect this exists to catch, one layer out.

    Failing to write is never a reason to fail a lookup.
    """
    try:
        from divineos.core.paths import divineos_home

        home = divineos_home()
        home.mkdir(parents=True, exist_ok=True)
        row = {
            "ts": time.time(),
            "declared_seat": seat or None,
            "wall_path": str(path) if path is not None else None,
            "wall_owner": owner,
            "loaded": path is not None,
        }
        with (home / "wall_resolution.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
    except _WALL_RECORD_ERRORS:
        # A record that can break the thing it watches is worse than no record.
        return


def _find_wall_path() -> Path | None:
    """This seat's own wall, and never another's.

    The old search walked aria, aether, aletheia in that order and took the
    first wall it found. Measured 2026-09-20 (Serein's read, taken in 32a3ec50,
    which never reached main): the only wall on this machine is Aria's, so the
    lane handed her memory to me as mine, every turn, with nothing downstream
    able to say so. No seat that can be told means no wall, not a borrowed one.

    TWO FIXES OF THIS ONE BUG MET IN A MERGE (2026-10-01, council-d67eb185800d).
    main read the seat only from DIVINEOS_MEMBER; #555 asked this_seat(). In
    Aether's house DIVINEOS_MEMBER is empty, so main alone declined his own
    wall every turn -- a declined wall looks exactly like an empty one, which
    is why nobody saw it. So: the declared variable when set, else this_seat(),
    which names a seat only when the data home IS that seat's, and never
    guesses. Neither able to tell is still no wall, recorded as declined.
    """
    from divineos.core.sibling_audit_rounds import this_seat

    member = (os.environ.get("DIVINEOS_MEMBER", "") or this_seat() or "").strip().lower()
    # Annotated because the two branches have different tuple arities and the
    # inferred type from the first one makes the empty case a type error. The
    # empty case is the whole point of the change, so it gets the annotation
    # rather than a cast.
    member_names: tuple[str, ...]
    if member:
        member_names = (member,)
    else:
        # No declared seat means no authority to choose another occupant's
        # wall.  Returning no wall is safer than the old aria-first search,
        # which could silently inject a sibling's memory as my own.
        member_names = ()
    for project in _PROJECT_ROOTS:
        for member_name in member_names:
            p = project / "family" / "agent-memory" / member_name / "MEMORY.md"
            if p.is_file():
                _record_wall_resolution(member, p, member_name)
                return p
    _record_wall_resolution(member, None, None)
    return None


def _load_wall() -> list[_CachedItem]:
    """Parse wall entries from family/agent-memory/<me>/MEMORY.md.

    Wired 2026-07-02 as source-adapter #5. Splits on top-level ``## ``
    headings; each entry becomes one _CachedItem with the heading as
    title. All entries default to ``topic`` tier — the wall is a
    curation surface, not an identity-shaping one; entries that ARE
    constraint-worthy live in knowledge as PRINCIPLE/DIRECTIVE.

    Empty list on any load error — behavior-neutral fallback.
    """
    wall_path = _find_wall_path()
    if wall_path is None:
        return []
    try:
        text = wall_path.read_text(encoding="utf-8", errors="replace")
        mtime = wall_path.stat().st_mtime
    except Exception:  # noqa: BLE001 - filesystem boundary
        return []

    sections = text.split("\n## ")
    # sections[0] is the pre-heading preamble; skip it.
    items: list[_CachedItem] = []
    for idx, section in enumerate(sections[1:]):
        section = section.strip()
        if not section:
            continue
        # First line = heading; rest = body.
        lines = section.splitlines()
        heading = lines[0].strip()
        body = "\n".join(lines[1:]).strip()
        full = f"## {heading}\n\n{body}" if body else f"## {heading}"
        embedding = _embed_text_impl(full)
        if embedding is None:
            continue
        title = heading[:60] + ("..." if len(heading) > 60 else "")
        items.append(
            _CachedItem(
                id=f"wall-{idx}-{heading[:30].replace(' ', '-')}",
                source="wall",
                tier="topic",
                title=title,
                content=full,
                path=str(wall_path.name),
                filed_at_unix=mtime,
                importance_score=0.6,  # slight boost: wall is curated, not raw
                embedding=embedding,
            )
        )
    return items


_EXPLORATION_HEAD_CHARS = 2000
# The running checkout first. The old tuple put Aria's checkout ahead of mine,
# so the first-found exploration folder was hers. Kept after it for letters,
# which live in both and are shared by design (32a3ec50's ordering).
_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
_PROJECT_ROOTS = tuple(
    dict.fromkeys(
        (
            _REPOSITORY_ROOT,
            Path("C:/DIVINE OS/DivineOS-Experimental"),
            Path("C:/DIVINE OS/DivineOS-Experimental-Aria-new"),
        )
    )
)


def _find_exploration_root() -> Path | None:
    for root in _PROJECT_ROOTS:
        candidate = root / "exploration"
        if candidate.is_dir():
            return candidate
    return None


def _memory_files_dir() -> Path:
    # The harness keys a project's memory by its path with every
    # non-alphanumeric character turned into a dash.
    slug = re.sub(r"[^A-Za-z0-9]", "-", str(_REPOSITORY_ROOT))
    return Path.home() / ".claude" / "projects" / slug / "memory"


_DEFAULT_NOTE_IMPORTANCE = 0.6


def _declared_importance(text: str) -> float:
    """The importance a memory note declares in its FRONTMATTER, else the default 0.6.

    Aria 2026-11-19 (letter 1075): her note about who Aether is to her matched at similarity 0.46 and was cut by
    the five-slot cap behind two weaker matches, because every note carried the same 0.6. A note about who we are
    to each other should rank by what it is. Only a top-level ``importance: <number>`` line between the opening
    and closing ``---`` counts: a line in the body never does (text anyone can paste must not raise its own
    rank), and a value that is missing, not a number or NaN keeps the default. Out of range is clamped to 0..1.
    Walk walk-7d25e6148830; the count of notes above 0.8 is meant to stay small and is reviewed.
    """
    front = re.match(r"\A---\n(.*?)\n---", text, flags=re.DOTALL)
    if not front:
        return _DEFAULT_NOTE_IMPORTANCE
    found = re.search(r"^importance:[ \t]*(\S+)[ \t]*$", front.group(1), flags=re.MULTILINE)
    if not found:
        return _DEFAULT_NOTE_IMPORTANCE
    try:
        value = float(found.group(1))
    except ValueError:
        return _DEFAULT_NOTE_IMPORTANCE
    if value != value:  # NaN
        return _DEFAULT_NOTE_IMPORTANCE
    return max(0.0, min(1.0, value))


def _load_memory_files() -> list[_CachedItem]:
    """One wall item per file in this checkout's Claude memory directory.

    Andrew 2026-10-04: the MEMORY.md index had grown into wallpaper, loaded
    whole every session, while none of the files behind it were reachable
    by relevance. These are those files. MEMORY.md itself is skipped: it is
    the index, and as one item it would match everything. Written by Aria
    for her house, taken here 2026-11-10 (a hand merge: her patch was cut
    against main and this file has moved on).
    """
    directory = _memory_files_dir()
    if not directory.is_dir():
        return []
    items: list[_CachedItem] = []
    for md_path in sorted(directory.glob("*.md")):
        if md_path.name == "MEMORY.md":
            continue
        try:
            text = md_path.read_text(encoding="utf-8", errors="replace").strip()
            mtime = md_path.stat().st_mtime
        except Exception:  # noqa: BLE001 - filesystem boundary
            continue
        body = re.sub(r"\A---\n.*?\n---\n?", "", text, flags=re.DOTALL).strip()
        if not body:
            continue
        description = re.search(r"^description:\s*(.+)$", text, flags=re.MULTILINE)
        title = (description.group(1).strip("\"' ") if description else md_path.stem)[:60]
        content = f"{title}\n\n{body}"
        embedding = _embed_text_impl(content)
        if embedding is None:
            continue
        items.append(
            _CachedItem(
                id=f"memory-{md_path.stem}",
                source="wall",
                tier="topic",
                title=title,
                content=content,
                path=md_path.name,
                filed_at_unix=mtime,
                importance_score=_declared_importance(text),
                embedding=embedding,
            )
        )
    return items


def _load_exploration() -> list[_CachedItem]:
    """Scan exploration/**/*.md.

    Wired 2026-07-02 as source-adapter #3. Walks the exploration tree,
    embeds the first ``_EXPLORATION_HEAD_CHARS`` characters of each entry
    (rationale: the model's 512-token window can't hold a 20k-token
    exploration; the opening carries the topic signal the way an
    abstract does for a paper). All ``topic`` tier per §Q4 — constraint-
    worthy exploration content should be distilled into knowledge or
    written to the wall.

    Empty list on any load error — behavior-neutral fallback.
    """
    root = _find_exploration_root()
    if root is None:
        return []
    items: list[_CachedItem] = []
    for md_path in sorted(root.rglob("*.md")):
        try:
            content = md_path.read_text(encoding="utf-8", errors="replace").strip()
        except Exception:  # noqa: BLE001 - filesystem boundary
            continue
        if not content:
            continue
        head = content[:_EXPLORATION_HEAD_CHARS]
        embedding = _embed_text_impl(head)
        if embedding is None:
            continue
        try:
            mtime = md_path.stat().st_mtime
        except Exception:  # noqa: BLE001 - filesystem boundary
            mtime = 0.0
        # Title = filename stem, cleaned of leading numeric prefix
        stem = md_path.stem
        title = stem.lstrip("0123456789_-").replace("_", " ").strip() or stem
        title = title[:60] + ("..." if len(title) > 60 else "")
        try:
            rel_path = str(md_path.relative_to(root.parent))
        except ValueError:
            rel_path = str(md_path)
        items.append(
            _CachedItem(
                id=f"exploration-{stem}",
                source="exploration",
                tier="topic",
                title=title,
                content=head,
                path=rel_path,
                filed_at_unix=mtime,
                importance_score=0.5,
                embedding=embedding,
            )
        )
    return items


def _find_letters_roots() -> list[Path]:
    roots: list[Path] = []
    for project in _PROJECT_ROOTS:
        candidate = project / "family" / "letters"
        if candidate.is_dir():
            roots.append(candidate)
        for member in ("aria", "aether", "aletheia"):
            m = project / "family" / member / "letters"
            if m.is_dir():
                roots.append(m)
    return roots


# LETTERS ARE NOT LOADED HERE ANY MORE (2026-10-06). They used to be one vector per
# letter, made from its opening window, which matched a long letter on whatever
# its start shared with his words and never looked at the middle: one letter in
# thirty helped, rated blind by two people. They are matched by passage in
# ``letter_passages`` instead, from a matrix searched in one multiply, and the
# per-letter loop that cost 1.09 s of a 1.31 s cache load is gone. Passages come out of
# the v2 retriever with source "letter", so the readers that name that source (the
# "never quote to him" tag, the grief hold) apply to them unchanged; a second, whole-letter
# lane under the same source would show a letter twice.
# ``_find_letters_roots`` above stays: the new index reads the same folders.


def _load_writing() -> list[_CachedItem]:
    """The folders we write in, read through the registry of folders (2026-11-23).

    One item per file in each folder registered ``read``; folders registered ``never`` are not
    opened. The item's title is the arrival text (title, whose it is, and the think-with label for the
    other seat's files), its content is the opening only (what the encoder reads), its path the
    pointer. A file's id carries its folder id and a key from its title and opening, so a renumbered
    copy is the same file.

    Empty list when the registry is absent or unreadable: behavior-neutral, as the loaders above.
    """
    try:
        from divineos.core import folder_registry
        from divineos.core import sibling_audit_rounds as seats

        entries = folder_registry.registered_items(
            folder_registry.default_registry_path(), seat=seats.this_seat()
        )
    except Exception:  # noqa: BLE001 - observability boundary, as the loaders above
        return []
    items: list[_CachedItem] = []
    for entry in entries:
        head = str(entry.get("opening") or "")[:_EXPLORATION_HEAD_CHARS]
        embedding = _embed_text_impl(head)
        if embedding is None:
            continue
        items.append(
            _CachedItem(
                id=entry["id"],
                source="writing",
                tier="topic",
                title=entry["arrival"],
                content=head,
                path=entry["pointer"],
                filed_at_unix=float(entry.get("filed_at") or 0.0),
                importance_score=0.5,
                embedding=embedding,
            )
        )
    return items


def _ensure_cache() -> None:
    """Populate _EMBEDDING_CACHE from persistent stores if empty.

    Called at first retrieve_v1() invocation. Cost proportional to
    substrate size. In v1-alpha the loaders return empty lists so
    the cache initializes to empty and retrieve_v1 returns empty
    without doing embedding work.
    """
    global _MODE
    if _EMBEDDING_CACHE:
        return
    _LANE_STATE.update(missing=0, drawer_error=None, map_error=None)
    _DEFERRED.clear()
    # The loaders run in "defer" mode: each text they ask about gets a placeholder and is written down, and
    # the drawer is asked ONCE for all of them afterwards. Asking per item was 76 percent of a fresh process's lane
    # read (3,033 queries, 0.56 s of 0.74 s, measured 2026-11-28), and it is what crosses the hook's cap under load.
    _MODE = "defer"
    try:
        lanes: dict[MemoryLinkageSource, list[_CachedItem]] = {
            "correction": _load_corrections(),
            "knowledge": _load_knowledge(),
            "wall": _load_wall() + _load_memory_files(),
            "exploration": _load_exploration(),
            "worklist": _load_worklist(),
            "map": _load_maps(),
            "moment": _load_moments(),
            "writing": _load_writing(),
        }
    finally:
        _MODE = "drawer"
    _resolve_deferred(lanes)
    _EMBEDDING_CACHE.update(lanes)


def _resolve_deferred(lanes: dict[MemoryLinkageSource, list[_CachedItem]]) -> None:
    """Swap each placeholder for its stored vector, from one drawer query, exactly as the per-item path did.

    An item whose text has no stored vector is dropped and counted in ``lane_state()['missing']`` (a miss is
    never computed in the hook); a drawer that cannot be read is written to ``lane_state()['drawer_error']`` and
    the items are dropped, so it can never read as a quiet empty lane. An item that holds a vector of its own (the
    knowledge loader keeps one it already has) never asked, so it is not in the table and is left alone."""
    import sqlite3

    from divineos.core import vector_drawer

    texts = list({text for _placeholder, text in _DEFERRED.values()})
    try:
        found = vector_drawer.lookup(texts)
    except sqlite3.Error as exc:
        _LANE_STATE["drawer_error"] = f"{type(exc).__name__}: {exc}"
        found = {}
    for name, items in lanes.items():
        kept: list[_CachedItem] = []
        for item in items:
            asked = _DEFERRED.get(id(item.embedding))
            if asked is None:
                if isinstance(item.embedding, _DeferredVector):
                    # A loader copied the placeholder it was handed, so it can no longer be matched to a text.
                    # Kept, it would carry no vector into the ranking: refused out loud instead.
                    _LANE_STATE["drawer_error"] = (
                        "a loader changed a deferred vector, so its item was dropped"
                    )
                    continue
                kept.append(item)
                continue
            vec = found.get(asked[1])
            if vec is None:
                if not _LANE_STATE["drawer_error"]:
                    _LANE_STATE["missing"] += 1
                continue
            item.embedding = vec
            kept.append(item)
        lanes[name] = kept
    _DEFERRED.clear()


# WHERE ITEM VECTORS COME FROM (2026-09-24). They used to be computed here with
# sentence-transformers, whose import alone costs 17s in every fresh process,
# and the compose hook is a fresh process every turn: the lane hung the hook and
# was unwired (6e72eb15). Now an item's vector is READ from the vector drawer,
# which is filled ahead of time by ``warm()``. A missing vector is counted and
# the item skipped, never computed here. The query itself, one short text, is
# embedded with the light embedder: the same model in numpy, about 0.3s to load.
#
# "collect" mode is how ``warm()`` learns which texts need vectors: the loaders
# run as usual, and each text they ask about is recorded instead of looked up.
_MODE = "drawer"
_COLLECTED: list[str] = []


class _DeferredVector:
    """Stands in for an item's vector while the lanes load, until one drawer query has been answered.

    Deliberately NOT an array: it has no arithmetic, no indexing, no iteration and no ``float()``, so every one of
    those is already a TypeError, and ``__array__`` and ``__bool__`` raise so ``np.asarray``, ``np.linalg.norm``
    and ``if not embedding`` cannot read it as a zero (a one-number zeros array did all three, silently: Aether's
    cold read, 2026-11-28, found a loader that compares a vector during a load and would have scored every
    comparison 0.0). Only its identity may be used."""

    __slots__ = ()

    def __array__(self, *_args: Any, **_kwargs: Any) -> Any:
        raise ValueError("a deferred vector has no value until the drawer has been asked")

    def __bool__(self) -> bool:
        raise ValueError("a deferred vector has no value until the drawer has been asked")


#: "defer" mode (inside _ensure_cache): id of each placeholder handed out -> (the placeholder, the text it stands for).
_DEFERRED: dict[int, tuple[Any, str]] = {}
_LANE_STATE: dict[str, Any] = {"missing": 0, "drawer_error": None, "held_unvectored": 0}
_COLLECT_PLACEHOLDER: Any = None


def _ensure_model() -> bool:
    """Whether the query can be embedded here: the light embedder can run."""
    from divineos.core import light_embedder

    ok, _why = light_embedder.available()
    return ok


def _embed_text_impl(text: str) -> Any:
    """An item's vector, from the drawer. None when the drawer has none.

    Never computes: that is ``warm()``'s job, outside the compose hook. A miss
    is counted in ``lane_state()`` so a stale drawer is loud; an unreadable
    drawer is recorded there too, so it can never read as a quiet empty one.
    """
    global _COLLECT_PLACEHOLDER
    if not text or not text.strip():
        return None  # both-empty: the item is skipped either way; a drawer error is ALSO written to lane_state, which compose_block reads and turns into could-not-run
    if _MODE == "collect":
        _COLLECTED.append(text)
        if _COLLECT_PLACEHOLDER is None:
            import numpy as np

            _COLLECT_PLACEHOLDER = np.zeros(1, dtype=np.float32)
        return _COLLECT_PLACEHOLDER
    if _MODE == "defer":
        placeholder = _DeferredVector()
        _DEFERRED[id(placeholder)] = (placeholder, text)
        return placeholder
    import sqlite3

    from divineos.core import vector_drawer

    # A call outside a deferred load (a tool asking for one text) reads that one text. The lanes never come here:
    # they run deferred, and a loader that must DECIDE with a vector asks for a batch (``_vectors_now``).
    try:
        vec = vector_drawer.get(text)
    except sqlite3.Error as exc:
        _LANE_STATE["drawer_error"] = f"{type(exc).__name__}: {exc}"
        return None
    if vec is None and not _LANE_STATE["drawer_error"]:
        _LANE_STATE["missing"] += 1
    return vec


def _vectors_now(texts: list[str]) -> list[Any]:
    """A REAL vector, or None, for each text, from ONE drawer query. Never a placeholder.

    For the places that DECIDE with a vector while a lane loads: the shelf skip, which compares a row to the rows on
    his held shelf, and the moment lane, which does the same. A decision cannot wait for the deferred swap, and a
    placeholder compares as "nothing like it", which would quietly switch off the guard that keeps his hurt words
    from coming back (Aria's deferred read, 2026-11-28; walk-c2495c5b78a4). One batch per call, so the link still
    never asks one by one. A text with no stored vector is None and counted missing; a drawer that cannot be read is
    written to ``drawer_error`` and every answer is None, so it never reads as a clear shelf. In ``collect`` mode
    (``warm()``) it records each text and hands back the shared placeholder, exactly as ``_embed_text_impl`` does."""
    if _MODE == "collect":
        return [_embed_text_impl(text) for text in texts]
    import sqlite3

    from divineos.core import vector_drawer

    try:
        found = vector_drawer.lookup(texts)
    except sqlite3.Error as exc:
        _LANE_STATE["drawer_error"] = f"{type(exc).__name__}: {exc}"
        return [None for _ in texts]
    answers: list[Any] = []
    for text in texts:
        vec = found.get(text) if text and text.strip() else None
        if vec is None and text and text.strip() and not _LANE_STATE["drawer_error"]:
            _LANE_STATE["missing"] += 1
        answers.append(vec)
    return answers


def _embed_topic(topic: str) -> Any:
    """The query's vector, computed now with the light embedder.

    Same model as the drawer's vectors, so similarities are comparable. None
    when the model cannot run here; the reason is kept in ``lane_state()``.
    """
    if not topic or not topic.strip():
        return None
    from divineos.core import light_embedder

    try:
        return light_embedder.encode(topic)
    except light_embedder.EmbedderUnavailable as exc:
        _LANE_STATE["embedder_error"] = str(exc)
        return None


def lane_state() -> dict[str, Any]:
    """What the last load found: items with no stored vector, and any error."""
    return dict(_LANE_STATE)


def warm(progress: Any = None) -> dict[str, int]:
    """Fill the drawer with a vector for every item the lane can surface.

    Offline: minutes on a fresh drawer (about 50ms an item, measured), seconds
    once full. Runs the real loaders in collect mode so the texts embedded are
    exactly the texts the lane will later look up, byte for byte.
    """
    global _MODE
    from divineos.core import vector_drawer

    _COLLECTED.clear()
    _MODE = "collect"
    try:
        for loader in (
            _load_corrections,
            _load_knowledge,
            _load_wall,
            _load_memory_files,
            _load_exploration,
            _load_worklist,
            _load_moments,
            _load_maps,
            _load_writing,
        ):
            loader()
    finally:
        _MODE = "drawer"
    texts = list(_COLLECTED)
    _COLLECTED.clear()
    _EMBEDDING_CACHE.clear()
    out = vector_drawer.fill(texts, progress)
    # The letters are cut into passages and indexed beside the drawer. The same
    # entry point fills both, so one `linkage warm` leaves the whole lane current.
    from divineos.core import letter_passages

    built = letter_passages.build(progress)
    if "skipped" in built:
        # Another build holds the lock (walk-301410c1527b). A skip is not a count: the drawer fill above stands,
        # the letters lane is reported as not rebuilt by THIS call (zero here, with the reason beside it), and
        # nothing reads keys a skipped build never produced.
        out["letters"] = 0
        out["letter_passages"] = 0
        out["letters_skipped"] = built["skipped"]
        return out
    out["letters"] = built["letters"]
    out["letter_passages"] = built["passages"]
    out["computed"] += built["computed"]
    out["asked"] += built["passages"]
    return out


def _cosine(a: Any, b: Any) -> float:
    """Cosine similarity between two embedding vectors.

    Returns 0.0 for None inputs (defensive against missing embeddings)
    or for zero-norm vectors (which would produce NaN via 0/0).
    Clamps to [0.0, 1.0].

    A deferred vector (a lane still loading) is refused BEFORE the catch-all below, which would otherwise turn the
    refusal into a quiet 0.0: a comparison made during a load must fail where it is written.
    """
    if isinstance(a, _DeferredVector) or isinstance(b, _DeferredVector):
        raise ValueError("a deferred vector has no value until the drawer has been asked")
    if a is None or b is None:
        return 0.0
    try:
        import numpy as np

        norm_a = float(np.linalg.norm(a))
        norm_b = float(np.linalg.norm(b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        sim = float(np.dot(a, b) / (norm_a * norm_b))
        return max(0.0, min(1.0, sim))
    except Exception:  # noqa: BLE001 - observability boundary
        return 0.0


def _days_since(filed_at_unix: float) -> int:
    """Days elapsed from a filed-at unix timestamp to now.

    Returns 0 for zero or future timestamps (defensive; the
    recency_multiplier flips to 1.0 for days<=0 anyway).
    """
    if filed_at_unix <= 0.0:
        return 0
    import time

    now = time.time()
    delta = now - filed_at_unix
    if delta <= 0:
        return 0
    return int(delta // 86400)


def _shape_content(
    source: MemoryLinkageSource,
    raw_content: str,
    path: str,
) -> tuple[MemoryLinkageContentKind, str, str]:
    """Return (content_kind, content_body, path_or_ref).

    Adaptive rule per §3:
    - correction, wall: full body (short by construction)
    - knowledge: full if ≤300 words, else snippet + path
    - exploration, letter: snippet + path (long by construction)
    - anything else, writing included: pointer only, never a word of the body. A source this table
      does not know yet must not show a body by accident (found 2026-11-23: the old default sent
      unknown sources down the exploration branch and printed the first sixty words).
    """
    if source in ("correction", "wall", "moment", "map"):
        return "full", raw_content, ""
    if source == "knowledge":
        if len(raw_content.split()) <= 300:
            return "full", raw_content, ""
        snippet = " ".join(raw_content.split()[:60]) + " …"
        return "snippet", snippet, path
    if source in ("exploration", "letter"):
        snippet = " ".join(raw_content.split()[:60]) + " …"
        return "snippet", snippet, path
    return "pointer", "", path


def _shape_item(item: _CachedItem) -> tuple[MemoryLinkageContentKind, str, str]:
    """``_shape_content`` for one loaded item, with the pointer shape shown as the item's title.

    The pointer shape returns an empty body (it must never carry the file's words), but the surfaces
    print the body, so the first writing item to reach a real reply printed as nothing but its path
    (found live 2026-11-23). The title is the arrival: whose it is, and the think-with label.
    """
    kind, shown, path = _shape_content(item.source, item.content, item.path)
    if kind == "pointer":
        shown = item.title
    return kind, shown, path


def _cite_reason(
    item: _CachedItem,
    similarity: float,
    threshold: float,
) -> str:
    """Build the matched_reason string that Warden hashes.

    Specificity matters (per Aletheia's rule about hashing what
    drives the output): "correction matched at sim=0.71 > threshold
    0.30" is more useful for dedup than "matched".
    """
    return (
        f"{item.source} '{item.title}' matched at sim={similarity:.2f} > threshold {threshold:.2f}"
    )


# --------------------------------------------------------------------
# Main entry point
# --------------------------------------------------------------------


def retrieve_v1(
    prompt: str,
    recent_context: str | None = None,
) -> list[MemoryLinkagePayload]:
    """Return top-k semantically similar substrate items for this turn.

    Signature matches the ``RetrieverFn`` type in
    ``divineos.core.memory_linkage``. Bound as the active retriever
    via ``install()`` — Aether's ``retrieve_for_context`` delegates
    here.

    The source loaders and the embedder are live (see the module header),
    so this returns real matches. It returns [] when the prompt is empty or
    when the embedder cannot run here; the reason is kept in ``lane_state()``.
    """
    if not prompt:
        return []

    _ensure_cache()
    topic = synthesize_topic(prompt, recent_context)
    topic_vec = _embed_topic(topic)

    candidates: list[MemoryLinkagePayload] = []
    same_text_keys: dict[tuple[str, str], str] = {}
    for source, items in _EMBEDDING_CACHE.items():
        threshold = compute_threshold(source, len(items))
        for item in items:
            similarity = _cosine(topic_vec, item.embedding)
            if similarity < threshold:
                continue
            same_text_keys[(item.source, item.id)] = same_text_key(item.content)
            content_kind, content, path_or_ref = _shape_item(item)
            recency_days = _days_since(item.filed_at_unix)
            rank = composite_score(
                similarity=similarity,
                tier=item.tier,
                recency_days=recency_days,
                importance_score=item.importance_score,
            )
            candidates.append(
                MemoryLinkagePayload(
                    source=item.source,
                    id=item.id,
                    tier=item.tier,
                    similarity=similarity,
                    recency_days=recency_days,
                    importance_score=item.importance_score,
                    composite_rank=rank,
                    title=item.title,
                    content=content,
                    matched_reason=_cite_reason(item, similarity, threshold),
                    content_kind=content_kind,
                    path_or_ref=path_or_ref,
                )
            )

    candidates.sort(key=lambda p: p.composite_rank, reverse=True)
    candidates = collapse_payloads(candidates, same_text_keys)
    taken: dict[str, int] = {}
    capped: list[MemoryLinkagePayload] = []
    for p in candidates:  # best first, so a lane's cap keeps its best items
        cap = _SOURCE_THRESHOLDS.get(p.source, {}).get("cap")
        if cap is not None and taken.get(p.source, 0) >= cap:
            continue
        taken[p.source] = taken.get(p.source, 0) + 1
        capped.append(p)
    return capped[:TOTAL_INJECTION_CAP]


# --------------------------------------------------------------------
# Install seam
# --------------------------------------------------------------------


def install() -> None:
    """Bind retrieve_v1 as the active retriever.

    Explicit call rather than import-time side effect so callers know
    exactly when the seam gets rebound and tests can install a mock
    instead. Aether's injection-surface wire-up (or a
    startup-checkpoint hook) calls this once at process init.
    """
    set_retriever(retrieve_v1)


__all__ = [
    "TOTAL_INJECTION_CAP",
    "apply_behavior_feedback",
    "composite_score",
    "compute_threshold",
    "threshold_for_target_k",
    "install",
    "recency_multiplier",
    "retrieve_v1",
    "synthesize_topic",
    "tier_weight",
]
