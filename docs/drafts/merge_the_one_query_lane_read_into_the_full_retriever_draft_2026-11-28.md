# Draft: merge Aria's one-query lane read into my full retriever, without losing his hurt-words guard (2026-11-28)

The idea, not a plan. Aria built (`e99ab90b0`, `37dd62770`, in her tree, nothing pushed): the lane loaders run in a
deferred mode that hands each text a placeholder, then one batched `vector_drawer.lookup` swaps in the real vectors;
the placeholder is a type that refuses arithmetic. `_ensure_cache` 0.74 s to 0.22 s on her seat. Dad: both seats run the
same mechanism; where we diverged, the best of both goes in for both. Read first:
docs/drafts/the_memory_link_does_not_time_out_on_his_messages_draft_2026-11-10.md and
docs/drafts/the_memory_link_reads_the_drawer_in_one_query_draft_2026-11-10.md (my whole-drawer read, which this replaces).

**What differs on my seat, found by reading her commit against my file.**
1. Four places DECIDE with a vector while loading: `_load_corrections` (line 518) and `_load_worklist` (571) pass the
   shown text's embedding to the shelf-skip closure; `_load_moments` (671) compares each chunk to the held rows;
   `_held_grief()` (755) embeds the held rows themselves. A placeholder cannot be compared, and `_cosine` has a
   catch-all (`except Exception: return 0.0`), so under a plain deferral the near-copy half of his hurt-words guard
   answers "not near" for everything, silently. The existing guard tests replace `_embed_text_impl` with a fake, so
   they never run deferred and would keep passing.
2. Mine has three more lanes (letters, maps, moments) and `held_unvectored`, `map_error`.
3. Mine reads the whole drawer (`_DRAWER_ALL`, `all_vectors()`, 0.02 s now). His drawer grows if letter passages are
   adopted (hers: 62,360 vectors, 130 MB), so that read is dropped for asking only for what the lanes need. In 11-10
   I measured the batched lookup at 0.06 s for 6,801 texts and chose the whole read at 0.03; the reason has changed.

**The merge.**
- Take `e99ab90b0` then `37dd62770`, in that order. Keep all nine of my lanes under defer; keep `map_error` and
  `held_unvectored`; drop `_DRAWER_ALL`.
- New `_vectors_now(texts)`: one `vector_drawer.lookup` for a list, a REAL vector (or None) per text, never a
  placeholder. In `collect` mode (used by `warm()`) it records the texts and hands back the shared placeholder, so
  warm is unchanged. A drawer that cannot be read is written to `drawer_error`; a miss is counted as before.
- The four decision sites use it, one batch each (corrections: gather the shown texts, one lookup, then the same loop;
  same for worklist; moments per row; held shelf the ten or so texts). No per-item queries anywhere on the load path.
  Everything that only stores its vector (knowledge, wall, memory files, exploration, letters, maps, writing) stays deferred.
- A non-deferred call (a tool asking for one vector outside a load) reads that one text with `vector_drawer.get`.
- `_cosine` refuses a deferred vector before its catch-all (Aria's change).

**Tests first, because the existing ones do not cover this.** New tests run the REAL embedding path in defer mode
against a fake drawer: (a) a paraphrase of a held row is skipped by the corrections, worklist and moment lanes while
the rest of the lane is deferred; (b) an ordinary row is kept; (c) an unreadable shelf still silences the lane; (d) a
placeholder that reaches a comparison refuses out loud; (e) the block for three fixed prompts on my real store is
byte-identical before and after. (a) is watched failing against plain `defer` before the decision sites change. Three
existing tests pin the whole-drawer read (`test_the_memory_link_reads_the_drawer_in_one_query.py`): what they protect
(same vectors as one-by-one, a miss counted, an unreadable drawer recorded and never read as empty, a fresh load sees
what `warm()` just wrote, no per-item query on the load path) is kept and re-pointed at the new mechanism; the two that
only describe the in-memory copy are retired with the reason written down.

**What it must not do.** Weaken the guard to gain speed; change which rows are shown (only when the vectors are
fetched); add a second implementation of the lookup; raise the timeout.

**Falsifier.** If the block for three fixed prompts is not byte-identical before and after, the merge changed what is
shown. If first-call time on a loaded run does not fall, the lookups were not my cost (on my seat the letters lane,
about 1.0 s of 1.44 s, may be; this merge does not touch it, and I will say so).
