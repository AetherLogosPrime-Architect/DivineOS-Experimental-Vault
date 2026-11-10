# The memory link reads the drawer in one query (draft, 2026-11-10, Aether)

Author: Aether
Status: DRAFT. Order: walk (closed, walk-5031590ee9be), tests first, build in the live house and use it, then audit.

Follows `the_memory_link_does_not_time_out_on_his_messages_draft_2026-11-10.md`, which found the cost and named "try one batched query first".

## What I measured today, in one process, same machine

- Loaders only, no vector lookups: 1.5 s for 6,801 texts.
- One-by-one `vector_drawer.get` for those 6,801 texts: 1.29 s.
- One batched `lookup` of the same texts: 0.06 s.
- One read of the whole drawer (6,970 rows): 0.03 s.

So the per-item queries are about 1.3 of roughly 2.8 seconds, and reading the whole drawer once costs 0.03 s, forty times less. The loaders (reading the lanes) are the other half and are not changed here.

## The change

`vector_drawer.all_vectors()` returns every stored vector in one query, keyed by the drawer's own key. The memory link's per-item vector call looks each text up in that map in memory, loading it once per cache load (the load that fills the lanes), and rereads it on each fresh load so vectors that `warm()` just wrote are seen. A text with no stored vector is still counted missing; an unreadable drawer is still recorded in the lane state, never read as empty.

## What it must not do

- Change what he is shown: same vectors, same misses, same errors.
- Add a second path: the one-by-one call is no longer used by the link.
- Claim the whole fix: the loaders' own cost remains and is the next target.

## Falsifier

If the "memory-link-surface (timed out)" lines per day do not fall on a loaded day, the per-item lookups were not the cost under load.

## Tests, first

All vectors by key; an unreadable drawer raises and is recorded; no per-item query is made; the in-memory vector equals the one-by-one vector byte for byte; a missing text is counted; a fresh load rereads the drawer.
