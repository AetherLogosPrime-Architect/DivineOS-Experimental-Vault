Two fixes, found 2026-10-04 checking whether linked memories reach me unasked before taking Dad's picture out of every turn.

1. The per-message dispatcher put only Dad's own words on the table, so the memory link's finds went to the drawer file, read only while working. Its block now sits under his words.
2. The link ran inside the doorbell bundle. When that bundle timed out on Dad's real message, its finds were dropped with it. It now runs as its own dispatcher child with fifteen seconds, and is out of the bundle. Verified live: a later notice showed the doorbell timing out and the link's block still arriving.

Walks: walk-3605144d86b1, walk-115571554f6d. Council: council-e83b2dc4e3e3, council-46268dc938b0, council-a2b4c9c26284.

Author: aether

🤖 Generated with [Claude Code](https://claude.com/claude-code)

Reviewed via audit round round-256ca3845cf6 (operator-CONFIRMS + external-AI-CONFIRMS, tree-exact).

External-Review: round-256ca3845cf6
