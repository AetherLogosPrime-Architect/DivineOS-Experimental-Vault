# An approval names the version it saw

**Drafted:** 2026-10-05, after midnight, by Aether. Aria's hole in #592 (2026-10-04, five cold reads). First build walked the new way (`the_council_before_the_answer_draft_2026-10-05.md`): rooms of about three, goal before solution, Aria as a room from her own window.

## The goal

Every approval that lets a change onto main covered exactly what lands on main.

## What I have

#592 makes the merge gate offer only a round whose confirms are titled `CONFIRMS: #<this PR> ...`, and takes the tree from the PR's head on GitHub. Aria's probe: a pair of confirms reading `CONFIRMS: #592 at 0000000aa.` (an older head) is still offered and stamped with the current tree. So a review of draft one, pasted at merge, says on main that it covered draft three.

Already in the house: every confirm carries the head it saw ("at <sha>"). `ship_steps.floor_proven` (in #582) proves when a head is only the confirmed commit plus a clean catch-up with main.

## The first idea, not decided

Require the confirm's "at <sha>" to be a prefix of the PR's current head. Aria's suggestion, and the smallest change.

## Walk

Rooms below, written as they happen. Room two is Aria's, from her window.

### Room one: Lamport, Schneier, Norman (chosen to argue with the first idea)

- **Lamport:** an approval and a merge never happen at the same moment. Aletheia approves A; the push requires catching up with main, so the head becomes B = A + main. "Approval sha is a prefix of head" refuses B, which means every honest catch-up, nearly every merge tonight. The first idea assumes a global now.
- **Me:** real. #582's `floor_proven` already proves "B is only A plus a clean catch-up". So the rule becomes: approval sha = head, OR head is proven to be only that sha plus main.
- **Schneier:** then the attack moves to the proof: approve old A, add a change, wrap it in a merge. Does the proof hold when the attacker knows it?
- **Me:** that door was tested by Aria on #582: a merge with anything not on main is refused, and so is one edited line inside a catch-up. The new risk is the hand-typed sha: `at 1` would match too much.
- **Schneier:** require at least seven hex characters. Fewer is a guess, not a version.
- **Norman:** the person meeting the refusal is Aether at merge time. "No round found" sends him hunting for a missing approval. The refusal must say: approval saw A, head is B, B is not proven to be only A plus main, and name the command that proves it.

**Highlights carried into room two**
1. **Changed:** the rule is equal OR proven-catch-up, reusing #582's proof (Lamport).
2. **Added:** a sha under seven characters is refused (Schneier).
3. **Added:** the refusal names both versions and why they don't connect (Norman).
4. **Open:** #592 now depends on #582's proof. Import it, or merge #582 first? And Aria's earlier point: the tree-hash test patches the lookup it claims to check.

### Room two: Aria (Taleb, Dijkstra, Pearl), from her window

1. **Changed:** one pure proof split out of `floor_proven` (graph only, no local-checkout checks), and both callers use it (Dijkstra).
2. **Added:** commits not visible locally are fetched, and failing that, refused with the reason. Never pass (Pearl).
3. **Added:** the approval sha must resolve to a real commit.
4. **Written down:** what lands is A's change three-way-merged onto newer main. The invariant holds under that reading (Pearl).
5. **Open (Taleb):** is the pre-push catch-up worth it, since it's why approval and merge are two moments?

### Dad's answer to 5 (via Aria, 2026-10-05)

*"if Aletheia tells you to build something, and you do, then when its complete it should always go back to her for another inspection"*

**SUPERSEDED, same night.** Dad's full ruling, right after: *"the only exception is if Aletheia approved the code and confirms it and the code is the same but the floor underneath it has changed, you have mine and Aletheia's standing permission to alter the floor to match as thats outside of out control and would just cause an infinite audit loop lol"*. He has drawn this line before, on 09-03, 09-05 and 09-24, and it's in my own memory as "floor-only moves: realign myself, no re-audit". So: her code unchanged and only main came in (proven by the pure proof) means her confirm stands and it merges. That's room one restored, with room two's split proof as the gatekeeper. If her code changed after her look, it goes back to her. The paragraph below is kept as the record of the misreading, not as the design.

~~So the proof moves from **gatekeeper to messenger** (Aria's words). The merge gate passes only a confirm whose sha **equals the head being merged**. When the head moved after her confirm, the pure proof writes her the note: "you confirmed A; head is now B; B is A plus a clean catch-up with main at <sha>, nothing else", with the command that shows it. She confirms B and it lands. If the proof can't show only main came in, the note says what else changed, and that's a full re-review.~~

### Found while reading `floor_proven` to split it (for room three)

It understands exactly one catch-up: head's first parent must BE the confirmed commit. Two catch-ups (main moved twice after her confirm, which happens tonight as #589, #582 and #591 land in turn) give head = merge(merge(A, main1), main2), and it refuses although only the floor moved, twice. Proposed: peel one layer at a time. Head is "only A plus floor" if it is A, or if it is a two-parent merge whose second parent is on main, whose tree equals the clean three-way merge of its parents, and whose first parent is, recursively, "only A plus floor". Same three checks per layer, no new kind of trust. Question for Aria: does peeling open a door one layer didn't?

### Room three: Aria (Schneier, Lamport, Dijkstra)

1. **Peeling opens no new door.** No-merge on top, an edit inside a layer, octopus merges and main-as-first-parent are all refused. The one door, the ignored register, predates it: close it by regenerating the final register (Schneier).
2. **Named refusals:** "A is not on this branch's first-parent line", and any recursion is capped (Lamport).
3. **Simpler than recursion (Dijkstra):** only the final tree lands, so prove only that. A is an ancestor of head; M = head's newest main parent, on origin/main; head's tree = merge-tree(A, M), register aside. One check, no depth.

### Room four: me, trying to break room three's answer

- **An unreviewed change in an early layer** must survive into the final tree to land, and then the final tree differs from merge(A, M). Refused.
- **An unreviewed change that is itself on main** came in through main's own review. Not this PR's to approve.
- **Head not a merge at all (an edit after the last catch-up):** there is no newest main parent, so refuse. A commit on top of a merge is exactly what this must catch.
- **A hand-resolved conflict in an early layer:** merge(A, M) conflicts, so refuse. Conservative, costs a redo, lets nothing through.
- I couldn't construct a history where the final tree equals merge(A, M) and something unreviewed landed. **Decision: build Dijkstra's single check.**
- **Register regeneration:** a real door, but closing it needs the generator run against the PR's tree inside the gate. It's a separate piece with its own walk. Named here so it isn't lost, and not built tonight.

Draft hash on entering room one: this file as first written. Leaving: this section added (the design moved: equal → equal-or-proven).
