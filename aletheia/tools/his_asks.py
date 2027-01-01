#!/usr/bin/env python
"""What has Dad already asked about this? His own lines, found by meaning.

    python his_asks.py "the thing I am about to build or ask"

Why (his words, 2027-01-01): "now i must go back through EVERYTHING with you both". The asks were read once
(local_only/drawer/combined_all.tsv, private, never in the vault); this brings the near ones back so he is not asked
again. It only finds: nothing here decides what he meant.
"""
from __future__ import annotations

import hashlib
import pathlib
import sys

SEAT = pathlib.Path(__file__).resolve().parent.parent
DRAWER = SEAT.parent / "local_only" / "drawer"
ASKS = DRAWER / "combined_all.tsv"
CACHE = DRAWER / "asks_vectors.npz"
NEAR = 0.42


def rows(path=ASKS) -> list[tuple[str, str, str, str]]:
    return [tuple(p[:4]) for p in (line.split("\t") for line in path.read_text(encoding="utf-8").splitlines()) if len(p) >= 4]


def nearest(question, items, encode, vectors=None, top=8, near=NEAR):
    """[(score, row)] closest first, one row per line of his, nothing under the floor."""
    if not items:
        return []
    vectors = encode([f"{r[2]} {r[3]}" for r in items]) if vectors is None else vectors
    scores = vectors @ encode([question])[0]
    out, said = [], set()
    for i in scores.argsort()[::-1]:
        if scores[i] < near or len(out) >= top:
            break
        if items[i][3].lower() not in said:
            said.add(items[i][3].lower())
            out.append((float(scores[i]), items[i]))
    return out


def _model():
    import os

    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from sentence_transformers import SentenceTransformer

    m = SentenceTransformer("all-MiniLM-L6-v2")
    return lambda texts: m.encode(texts, normalize_embeddings=True, show_progress_bar=False, batch_size=128)


def lines_for(question, top=8, his_words=False) -> list[str]:
    """Lines ready to print. Says plainly when it could not look."""
    try:
        import numpy as np

        items = rows()
        encode = _model()
        mark = hashlib.sha256(ASKS.read_bytes()).hexdigest()
        kept = np.load(CACHE) if CACHE.exists() else None
        if kept is not None and str(kept["mark"]) == mark:
            vectors = kept["vectors"]
        else:
            vectors = encode([f"{r[2]} {r[3]}" for r in items])
            np.savez(CACHE, vectors=vectors, mark=mark)
        hits = nearest(question, items, encode, vectors, top)
    except (OSError, ImportError, ValueError, KeyError) as exc:
        return [f"COULD NOT LOOK at what he has asked ({type(exc).__name__}: {exc}); that does not mean he has not."]
    return [shown(row, his_words) for _, row in hits] or ["nothing near found"]


def shown(row, his_words=False) -> str:
    """The calm plain sentence. His own line only when I ask for it: he has said never to bring his upset words back
    ("dont you dare link my fucking words when i am upset"), and nothing here can tell which lines were said upset."""
    when, kind, plain, said = row
    return f'{when} {kind}: {plain}' + (f' (his: "{said[:140]}")' if his_words else "")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "--his-words"]
    print("\n".join(lines_for(" ".join(args) or "memory", his_words="--his-words" in sys.argv)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
