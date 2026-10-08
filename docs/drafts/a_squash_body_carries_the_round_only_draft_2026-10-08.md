# A squash body carries the round only (draft, 2026-10-08)

**What happened.** This morning I merged #582 by copying the pull request's own body into the squash message. The post-merge Integrity Audit went red on the merged commit: the trailer's tree-hash was the pull request HEAD's tree, and the squashed commit on main has a different tree (main had moved), so "no trailer tree-hash matches the commit's actual tree". The review was real (Aletheia signed that exact version, the round holds both confirms, every check on the branch was green); only the stamp on the merge commit was wrong, and per the audit doc a red badge on main is permanent short of rewriting history.

**Root cause, in two layers.**
1. A tree-hash can never be right in a squash message. A squash commit's tree is main plus the branch; it equals the branch head's tree only when main has not moved since the branch was cut. The passing merges this week (#596, #591) carried the round id only; one that carried a tree-hash (21ee8257f) passed only because its tree happened to match. The PR body is the right place for a tree-hash, since the pull request check binds the head's tree. The merge message is the wrong place.
2. The gate that guards `gh pr merge` (a) accepts any body containing an External-Review line, tree-hash or not, and (b) the ready-to-paste body it hands out when it blocks is built with the checkout's HEAD tree-hash, so its own suggestion has the same defect. I would have been handed a bad body had I followed it.

**Why I copied instead of using the tool.** The right tool (`divineos audit prepare-merge`, and since this morning `divineos ship`, which composes a round-only body) was one the council gate charged a walk for, so I skipped it. A gate that charges for the right tool teaches the wrong road; that is the same species as the read-only commands fixed earlier today, and prepare-merge and pr-merge-check are still charged.

**The repair, small and in the right place.**
- The gate refuses a `gh pr merge` whose message carries `External-Review: <round> tree-hash:<hex>` and says why, handing back the same body with the tree-hash removed (and names `divineos ship`).
- The body the gate hands out is built round-only.
- Only the External-Review LINE counts: the words "tree-hash" in prose do not.

**What it does not do.** It does not touch the PR-body trailer (the head's tree-hash belongs there). It does not fix the permanent red badge on cc4714dcd; that stays, with this note beside it. It does not widen the read-only verbs for prepare-merge and pr-merge-check; that is owed and next.

**Controls.** A body with the tree-hash form is refused on a guardrail pull request and on one that touches none; the round-only form passes; a body that merely mentions "tree-hash" in prose passes; the hint body contains no tree-hash; a non-merge command is untouched.
