# Two more hand-wired surfaces are live (draft, 2026-11-30)

**The idea.** Station 5 of the build board calls a surface "built and reachable by nothing" when it is not in the surface registry. `attic_pointer` and `ablation_summary` are not registered, yet the briefing command imports and calls each formatter by hand (`knowledge_commands.py`, and `attic_pointer` also in `multiplex_panels.py`). It is the same false line the 11-01 fix closed for `memory_journal`, back under two more names. On my seat it makes one real test fail, because that test expects the whole tree to have no unreachable surfaces.

**The change.** Add both names to `ALREADY_LIVE` in `surface_bridge.py` with a comment, and add one test for each that fails if the briefing's import-and-call goes away.

**Why it is safe.** `ALREADY_LIVE` only silences the dark-list claim; it routes nothing. The pinned test reads the caller's source, so an entry cannot outlive its call.

**How I know it worked.** The dark list for `divineos.core` is empty; the one failing test in the #884 set passes.

**Not in scope.** Making the list derive itself from the source (a text-match verdict, which I do not build); the #884 commits.

Prior art: reach-ebbd21cfb902 found none on the code axis; walk-721cd856fd96 closed with 8 lenses.
