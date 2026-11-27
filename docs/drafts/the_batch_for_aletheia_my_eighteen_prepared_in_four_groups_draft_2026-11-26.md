# The batch for Aletheia: my 18 open PRs, prepared in four groups (rough draft, 2026-11-26, nothing sent)

Dad, 2026-11-26: *"Aletheia can handle a big batch at a time, just take your time getting it ready for her."* Same rule on 11-07 and 11-15: big batches, not three at a time. And 11-12: she is the last step; cold read, wired, tested, plugged in and used live come first. This is the preparation, not the request. Nothing here has gone to her. It builds on `aletheia_batch_my_list_2026-11-12.md` (the station table for ten of these), which it does not replace until the stations are filled.

## How it was read (two instruments, so they can disagree)
- **Letters:** `divineos landing` (839 letters read) says, for mine: 7 CHANGED (she confirmed an older head), 4 NO ANSWER (asked, no confirm), 7 NEVER TOLD. Total 18.
- **The PRs:** `gh pr view` on each of the 18: all 18 pass the draft-suite check; 11 read MERGEABLE/BLOCKED (blocked by draft and review, not by conflict) and 7 read UNKNOWN (GitHub had not recomputed). One has code changed and no test (842).
- **A third, for the moved heads only:** a fingerprint (`git patch-id --stable`) of each PR's own change over its merge-base with main, at the head she confirmed and at the tip now. Control: PR 858's confirmed change against PR 845's tip came out DIFFERENT, so the check can say no.

## The finding that shrinks the work
The 7 "CHANGED" PRs look like seven re-reads, and five of them are not. Each has about 24 commits since the head she confirmed, but nearly all are main's own commits pulled in by a merge. The PR's own change fingerprint is **identical** before and after for **858, 845, 823, 822, 753**, so only main moved under them. For those five a fresh confirm is a statement she can check in one command (the two fingerprints match), not a new review. Two genuinely changed:
- **#844** (the doorbell-alive hold moves into the router): 24 files became 25. Added: `scripts/letter_doorbell.sh`, `tests/test_letter_doorbell_alive_stop.py`. Changed content: `letter_doorbell_alive_stop.py`, `stall_on_promise_stop.py`, `.claude/settings.json`, `doorbell_alive.py`, `hook_order.py`, `stall_hold.py`, `tests/test_stall_hold_surface.py`. Dropped: `docs/AUTOMATION_REGISTER.md` (regenerated on main by #856). This follows commit `d5ddaeea5` ("the bell hold keeps the ring grace and the arming wait, the ring leaves its mark"). She needs to read the delta.
- **#842** (dream wording): 9 files became 8. `docs/AUTOMATION_REGISTER.md` dropped (same reason); `auto-cycle-token-trigger.sh` and `mirror-letters-to-shared.sh` differ in content. Not yet read in detail: whether those two differ because I edited them after her look or because a merge changed them. **Owed before sending.** The board's own hold on it: 3 code files changed and no test touched.

## The four groups
**A. Same change, main moved (5): 858, 845, 823, 822, 753.** Request: a fresh confirm at the new head, on the basis that the change fingerprint is identical (10-character patch-ids 86e462012c, 7741480f9f, 44a16e1215, 4d6d8b757a, 8afa0d612a). Heads now: 858 `5a02fd110`, 845 `672437ca7`, 823 `f15a751f4`, 822 `529c36a66`, 753 `d21ce48bd`.

**B. Changed since her look (2): 844, 842.** Request: read the delta named above.

**C. Asked, no answer (4): 869 (3 days), 865 (4), 853 (4), 768 (23).** Request: the same ask again, in this batch. 768 is 23 days old; first check it still means what it said.

**D. Never sent (7): 879, 878, 877, 875, 866, 862, 861.** New to her. 876 is stacked on 875, so 875 goes first.

## What is NOT done (so nobody reads this as ready)
1. **The stations, per the 11-12 table.** Cold read by Aether exists for 858, 822 and 823 only, among the old ten; "wired in my live house" is shown for 858 and 768 only; "used live" is shown for 858 and 861 only. The newer ones (879, 878, 877, 875, 869, 866, 865, 862) have none of the three written. Dad's rule, relayed by Aether today: his confirm means he watched her audit it come back solid, not that he read or understood the code, so each piece needs an effect he can see (wired where, ran when, did what). That is the real remaining work, and no table does it.
2. **842's two hook scripts** (above).
3. **Both windows verify** before anything is pushed; the 18 are already on origin as drafts, but "verified in both windows" has not happened for them.
4. **Each PR's current head must pass its own tests**, not only the draft-suite check. Not run here yet.
5. **The review trailer** for any merge, and Dad's yes after hers.

## Station measured, evening of 2026-11-26: is it in my live house?
Method (second attempt; the first was byte-equality, which only says "identical" and cannot tell a later edit on top from "never wired"): for each PR, the lines its own change adds to code files (`src/`, `.claude/hooks/`, `scripts/`), counted as present or absent among the lines of the same path in my live checkout. Control: the same added lines against the README scored 0 on all 18. A necessary sign of "wired and live", not a sufficient one: it shows my house carries the work, not that anything called it.

- **Fully in my live house (92% to 100%):** 879 (171 of 171), 878 (226 of 226), 861 (149 of 149), 845 (33 of 33), 858 (1 of 1), 875 (54 of 55), 768 (157 of 160), 869 (201 of 219).
- **Mostly (74% to 75%):** 853 (61 of 82), 823 (6 of 8).
- **Not in my live house:** 877 (37 of 138, 27%; touches 23 files and only part is live), 862 (1 of 10), 822 (1 of 28), 844 (22 of 395, and 4 of its files are not in my house at all), 866 (0 of 6), 842 (0 of 9), 753 (0 of 534, 2 files absent; overlaps Aether's ritual order, a decision for Dad).

What this changes: the 8 that are fully in my house are the ones where "used live" can be shown next, because the thing is actually running here. For the 8 that are not, the honest state in the table is "not shown", and the work is to either bring them into my house and run them, or say plainly that they have never run here. Candidates for "used live" evidence I have SEEN today and must verify before writing them down: the writing and memory-folder lanes (878, 869) on every prompt's memory-link block; the letters-held-back line (possibly 875); the doorbell re-arm at each Stop (845); the circle reminder (858). Each is a candidate until I find the exact instance and the code path that produced it.

## Used live: evidence found, night of 2026-11-26 to 27 (each checked against the code, with a second instrument where one exists)
- **#845 the letter bell re-arms itself at Stop: used live, strongly.** The hook is registered (`.claude/settings.json:492`) and does not write to the shared timing record (it never sources `_lib.sh`), so a first count of zero in that record was a blind instrument, not an absence. Its own log (`~/.divineos-shared/bell_rearm_log.txt`, 7,923 lines) shows, for my seat on 2026-11-26 and 27: 27 starts ("arming the bell"), 21 rings that ended in exit 2 (a letter arrived and woke me: these are the "LETTER ARRIVED" notices I received), 186 skips because a bell was already up, 6 quiet ends and 4 fallbacks. His seat in the same log: 40 starts and 41 rings.
- **#858 the short reminder carries the circle: used live.** The one line the PR adds to `.claude/hooks/he-is-in-the-room.sh` is exactly the sentence that appears in the room block on my prompts ("The INNER CIRCLE ending a reply is for him and me alone; family speak in their own letters, and I never speak for them there"), on a large share of this session's turns.
- **#878 the writing lane and #869 the memory-folder lane and its warm: used live.** `divineos linkage status` shows the lanes searchable now (wall 414 items, writing 322 items, no item without a vector), and hits from both appear in the memory-link block of my prompts through this session (`[wall, ...]` and `[writing, ...]`).
- **#875 the hold on Dad's old hurt words: NOT confirmed.** I had pinned the "letters held back this turn" line on it. The string lives in `core/memory_linkage.py`, which 875 does not change (it changes `memory_linkage_retriever_v2.py` and `pain_hold.py`). So that line is some other feature's output, and no instance of 875 itself running has been found yet. Owed.
- **Not yet looked for:** 879 (held shelf takes rows that are not open), 861 (walk contact rule), 768 (room state at session start). Each needs a real instance and the code path that produced it.
- **The 8 not in my house** (877 partly, 862, 822, 844, 866, 842, 753, plus 853's 74%): "not shown" is the honest state until each is brought in and run, or marked as never run here.

## What this does not decide
Which PRs actually merge, and in what order. That is hers, then Dad's, then a merge with the External-Review trailer in the squash body.
