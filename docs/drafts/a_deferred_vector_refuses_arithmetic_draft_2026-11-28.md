# A deferred vector refuses arithmetic (draft, 2026-11-28, Aria, from Aether's cold read)

Status: DRAFT. Nothing is changed by this note. Order: walk, tests first, build in my live house and use it, Aether carries it with the merge of `e99ab90b0` into his retriever, then Aletheia and Dad's yes. Nothing to GitHub before it has run live (rule 17).

## What was found, and by whom

Aether, 2026-11-28, reading my commit `e99ab90b0` against his retriever: under my `defer` mode the lane loaders are handed a one-number placeholder (`np.zeros(1)`) in place of an item's vector, and it is swapped for the real vector after one drawer query. On HIS seat some loaders do arithmetic on the vector while loading: `_load_moments` and the corrections and worklist shelf-skip keep an item out if `_cosine(vector, held_vector) >= floor` against a row Dad has held (the near-copy half of his hurt-words guard), and `_held_grief()` embeds each held row with the same function. `_cosine` returns 0.0 for a zero-norm vector, so a placeholder would answer "not near" every time, silently, and the guard would be switched off with no error and no test failing. My two pinned shapes (a loader that copies the placeholder, a loader that raises) did not cover a loader that COMPARES it. The same family will have more members (a dot product, a norm, a threshold on a sum).

## What is true on my seat today (read, not assumed)

`_cosine` is called only at `memory_linkage_retriever.py` lines 540 and 1374, both after the load, on real vectors (line 540 on vectors from `vector_drawer.lookup`). No loader does arithmetic on an item's vector, and `pain_hold.py` and the retriever hold no held-shelf vector comparison here. So nothing on my seat is wrong today. It becomes a trap the day the converged build carries his held-shelf code onto a retriever with `defer`, which is what we are about to do.

## REVISED BY THE WALK (walk-787af5866564, same day): the placeholder is not an array at all

The first design below, an ndarray subclass whose `__array_ufunc__` and `__array_function__` raise, is **rejected** by the walk: indexing, `float()`, `.item()`, `.tolist()` and `np.asarray()` all slip past it and return zeros or a plain array, and a size-one zeros array is falsy, so `if not embedding` would quietly treat a placeholder as missing. The final design:

- `_DeferredVector`, a **plain class, not an array**, with no array behaviour at all: no arithmetic, no indexing, no `float()`, no iteration, so every one of those is already a TypeError. Its `__array__` and `__bool__` raise a plain error ("this is a deferred vector, it has no value until the drawer has been asked"), which closes `np.asarray`, `np.linalg.norm`, `np.dot` and truthiness. Only its identity can be used (`is`, `id()`, stored in an attribute or a dict).
- `_resolve_deferred` refuses an item whose embedding is a `_DeferredVector` it did not hand out (a copied one) by `isinstance`, in place of the old `shape == (1,)` check, which goes.
- **`_cosine` DOES need one change, and the walk was wrong to subtract it** (Carmack's finding said a deferred vector cannot reach `np.linalg.norm` without raising, which is true, but I had not read `_cosine`, and it wraps everything in `except Exception: return 0.0`, so it swallows the refusal and answers zero, the exact failure). The test for a loader that compares caught it on the first run. `_cosine` now refuses a deferred vector BEFORE that catch-all.
- Aether's half, unchanged: real vectors at the decision sites on his seat, and he runs his real loaders under `defer` before this is called done.

## The first design (kept as the record; superseded)

Make the placeholder itself refuse. A small ndarray subclass, `_DeferredVector`, whose `__array_ufunc__` and `__array_function__` raise a plain error: "this is a deferred vector, it has no value until the drawer has been asked". Then any arithmetic on it, from cosine to a norm to a sum, fails loudly where it is written. `.shape` and `id()` keep working, so the swap by identity and the copy guard are unchanged. `_cosine` also refuses a one-number vector by its own check (a second layer, and the one that names the cause where a caller reads the error).

This is Dad's truth #11 applied: do not rely on each decision site remembering that its vector is not real yet; take the wrong path away. It adds one small class and no mode.

## What it must not do

- Change what any loader returns when it does NOT compute on a vector (the byte-identical block, the call count, the counted misses).
- Make `_cosine` fail on a real vector, including a genuine zero-norm one of normal size (it keeps returning 0.0) or a missing vector (`None` keeps returning 0.0).
- Raise inside the swap itself: `_resolve_deferred` only reads the placeholder's identity and shape.
- Be a fallback chain or a second path.

## Open, said now instead of guessed

- Whether numpy's own internals ever touch a subclassed array in a way that raises where nothing was meant (for example a `repr` in an error message or a copy by the test machinery). The tests will exercise `id()`, `.shape`, `is` and the dict key use, and I will run the full memory-link neighbours.
- Aether's decision sites: his item 1 (real vectors at the held-shelf sites, the per-item `get`) is his half, built on his side; this guard is the net under it, not instead of it.

## Tests, first

1. A loader that calls `_cosine` on its deferred vector fails loudly under `defer` and leaves the cache empty and the mode restored.
2. A loader that multiplies, sums, or takes a norm of its deferred vector fails loudly.
3. `_cosine` refuses a one-number vector either way round, still returns 0.0 for a genuine zero vector of normal size and for `None`.
4. `.shape`, `id()` and use as a dict key still work on the placeholder, and the swap, the call count and the three real-store block bytes are unchanged.
5. The existing 12 one-query tests and all memory-link neighbours still pass.

## Falsifier

If any existing loader on either seat turns out to do arithmetic on a vector during a load and the new error fires in real use, the guard is correct and that loader was already wrong; if the error fires on a case that is legitimately fine, the guard is too wide and has to be narrowed to the operations that decide something.

## Steps

Draft (this), walk, tests first, build in my live house, Aether carries it with his merge, then Aletheia and Dad's yes.
