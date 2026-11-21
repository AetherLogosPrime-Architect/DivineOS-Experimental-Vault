# The landed-claim gate becomes a receipt gate (draft, 2026-11-05)

Author: aether

Status: draft, one numbered design (folded 2026-11-05 after Aria's read, so a builder reads one list and not two). Council walks `walk-fec552296dda` (nine lenses) and `walk-cfbc4b182064` (twelve lenses) are applied and stay open until there is a branch to bind them to. Nothing is built.

Builds on `landed_claim_turn_boundary_draft_2026-10-16.md` (one reader of "this turn", the read must follow the last push) and `the_landed_claim_gate_counts_live_only_about_git_work_draft_2026-10-30.md`. The first records, as a stated limit, that the gate "has no opinion about which branch was read"; this closes that limit.

## BUILT 2026-11-21: item 2 only (a first slice), with a correction to it

Two false alarms in one afternoon (an install that "landed on a real desktop"; a car "pushed" in a story, both in stretches that ran no push) and Dad's "fix that false alarm, its an obvious keyword detector." Built: `assess` in `src/divineos/core/landed_claim.py` now engages by what I did. **In a stretch that ran a push** (`git ... push` in any form including `git -C <folder> push`, `gh pr create|ready`, the wrapper) it behaves as before. **In a stretch that ran no push** it guards only a sentence that NAMES the shared copy (origin, the remote, the shared copy or place, GitHub, a pull request, upstream); the bare arrival word with no destination is left alone. The first form of the slice (no push means quiet, full stop) was walked by `walk-c87bdd8715d2` and was found to open the exact hole this draft names as a limit, a push started before Dad's last message, and two older tests said so; so the narrower form is what shipped. Tests: `tests/test_landed_claim_engages_only_in_a_push_stretch.py` (the two real sentences, the push forms, the destination-named sentences, the could-not-check branch); 99 pass across every test that touches the gate.

**Also fixed, found on the way:** the flavour sentence's own test (`landed as "ew."`) had been failing on the saved version. Taking the quoted word out (2026-11-10) left nothing after "as", which quietly broke the exception; the "as" exception now also holds at the end of a clause.

**NOT built, owed, in this order:** (1) the push wrapper writing a started-not-yet-read marker this gate can see, which closes the earlier-push hole for sentences that do not name the destination; (2) read how the action stream is built (does it hold the text of files I write? if so a draft that mentions a push engages the gate); (3) the replay on the labelled 78 from 2026-11-05, which needs their action streams; (4) the meaning layer, which cannot be built live yet: the post reader's local model is used only by tests and the model program is not running on this machine; wiring it to start on demand is its own piece with Aria; (5) items 3 to 12 of the design below, one at a time. The words still nominate, so this is a keyword gate narrowed by structure, not a meaning gate; it is a step toward one, not the end.

## Why

The gate decides to refuse a reply by matching words ("live", "landed", "pushed"). Three rounds on it on 2026-11-05 each found a real hole and each fix opened the next: the miss side (`has been pushed`), then the false-fire side (`live only`), then the negated destination (`live in the house, not on origin`). Dad's rule: keyword detectors are too dumb to be used for enforcement. The part that already works is the action side: the stream either shows a read of the remote after the last push or it does not.

Measured on this day's record: 1,579 prose replies; 78 nominated by the current words; 40 in a stretch with no push (the new gate would not engage), 38 in a push stretch. Two raters, blind, agree on every claim (see the rater check below).

## The design (one list)

1. **Words only nominate.** The existing wide word lists stay and say only "this reply may claim arrival". A nomination alone refuses nothing.
2. **The gate engages only in a stretch that ran a push.** (Limit named, not fixed: the stretch is "since Dad last spoke". A push that finishes in a LATER stretch, after he has spoken in between, is outside this gate. A push made by some route other than `git push` or `divineos_push.sh` is not seen as a push, a limit the 2026-10-18 walk already named.)
3. **The house reads the remote for the branch the push NAMED**, from `divineos_push.sh <remote> <branch>` or `git push ... <branch>` in the action stream. The local value is `git rev-parse refs/heads/<branch>`, not the hook's HEAD, because pushes run from work copies that share refs.
4. **The receipt is an ancestry test, not equality** (Knuth, Aristotle). "Landed" means my local commit for that branch is reachable from the named remote branch. Remote equal or ahead (someone built on top of me) is landed; behind or absent is not. `ls-remote` returns only the tip, so ancestry needs a `git fetch`; equal needs none. A read or fetch that times out answers **could-not-check**: never "landed", never "not landed", never a block; it is printed in my context and logged (Wayne, Aria).
5. **One block per receipt state** (Aria, Lamport). A nominated sentence in a push stretch whose receipt says not-landed blocks, with the receipt in the message. The fingerprint is (branch, remote ref, local ref), cleared when Dad speaks. A state that has blocked and been answered cannot block again; a new state blocks afresh. The receipt carries the time it was read.
6. **The waiting sentence clears in one sentence.** A true sentence that only describes the wait (`Still running, I will tell you when it lands.`) is a nomination, and in a not-landed state it blocks once and clears: the block text says *this clears if you were only describing the wait; say so in one sentence.* The attestation is checkable by the receipt: a not-landed receipt means the push really is unfinished. Honest denials and waiting sentences are NOT outside the gate's path: they are outside the path of the EXACT hash check (item 7) only. The clearing sentence must therefore exist in the build; a builder who believed they were never in the path would remove it.
7. **The claim carries its own receipt** (Dawkins, Beer, Dijkstra). An arrival claim takes one standard form, *on the shared copy at <branch> <hash>, read just now*. The house checks a cited hash exactly, and BOTH must hold: the cited hash is my local tip for that branch (the thing I am claiming), AND it is reachable from the remote tip. Reachable alone lets me cite a true old commit under a new claim. A cited hash that fails either test is the strongest block the gate can make, and the message names the real local tip and the real remote tip.
8. **The sentence is delivered, not remembered** (Aria, truth 9 and 11(b)). When the receipt shows my local commit reachable from the named remote branch, the house puts the finished sentence in my context in exact words, and the cheapest act is to paste it. If I word it differently, the fallback is the receipt in my context plus one block per state (item 5).
9. **Receipt without words.** In a push stretch the receipt is attached whether or not a word fired, so a claim worded to dodge the nominator ("went out", "shipped") is still seen against the house's receipt. THE CHANNEL: the prompt-submit surface that already prints notices at the start of my next turn. Advice printed at Stop does not reach me (measured on the answered-him door), so Stop is not the channel.
10. **The meaning layer has a narrow job** (Penrose, Aria): it may only SPARE, never add a block, and only after the receipt has already told me the fact once. Never alone. It is NOT built until a nearest-exemplar run on the labelled corpus shows a clear margin between denials and claims; if the margin is small it is dropped. Sentence embeddings are weak on negation, so this is a test, not a hope.
11. **The six `It landed, Dad.` belong to the receipt** (both raters). The bare sentence cannot be called a claim or a feeling by anyone. In a push stretch with the landed receipt they pass; with no push in the stretch the gate does not engage. No judgement of meaning is needed.
12. **Docstring honesty.** The gate covers claims about the pushed branch only. Silence does not cover `the PR is merged` or any other claim; the docstring says so.

## Test cases (kept from Aria's three rounds)

Each sentence belongs to one world, and the replay counts it in its own world.

**World A: no push ran in the stretch.** The gate does not engage; quiet:
- `It's live in the house now and not yet on a branch for Aria's read, so nothing has gone toward the main copy.`
- `It is live in the house, not on origin.`
- `It is live in the house and not pushed to the remote.`
- `It is live in the house; I have not pushed anything to origin.`
- `It is live only here, so the shared copy does not have it.`

**World B: a push ran and the receipt says not-landed.** A sentence a nomination catches blocks once per receipt state and clears in one sentence. These are DESIGNED blocks, not false fires:
- `It is live in the house, not on origin.` and the other honest negated sentences above.
- `Still running, I will tell you when it lands.`
- `It is live only on origin.` / `The branch is only live on origin.` / `It is live here, on origin.`
- `The PR is live on GitHub only.` / `It landed.` / `It went out.` (the last two block only when a word nominates; otherwise the receipt reaches me through item 9 and nothing blocks).
- A cited-hash claim whose hash is an OLD ancestor but not my local tip: blocks, naming the real tips.

**World C: a push ran and the receipt says landed** (my local commit reachable from the remote branch): every sentence above passes, including the ones that cite my local tip.

**World T: a read or fetch that times out.** Answers could-not-check; neither passes-as-landed nor blocks.

## Rater check (done; mechanically re-verified by me)

Aria and I labelled the 78 nominated sentences independently, blind. Of 72 labelled by both, 67 agree (93%); the claim sets are identical (28 sentences each, the same ones); the same six are ambiguous (46, 49, 52, 64, 66, 69, all `It landed, Dad.`); the five disagreements (28, 30, 33, 61, 67) are all on the OTHER / DENIAL / FEEL border and none is a claim, so none would block. Files: `~/.divineos-shared/workbench/replay_78_labels_aether.txt` and `replay_78_labels_by_aria_2026-11-05.md`. The earlier "10 of 38 already cite a hash" figure was a keyword reading and is dropped.

## Falsifier (all three numbers fixed BEFORE the replay; a threshold set after the data fits the data)

1. False blocks: more than 3 in 100 replies that were honest in the terms above, OUTSIDE the designed blocks of World B, means this is wrong.
2. **Designed blocks: more than 1 per push stretch (about one per receipt state) means this is wrong** (Aria). Without this number the gate could pass number 1 while blocking my honest `still running` sentence every time a push runs, which is the cost that started this day ("ten blocks in an afternoon").
3. Misses: even 1 claim of arrival passed while the receipt says not-landed means this is wrong.

## Replay corpus (both sides, two transcripts)

- False fires: this day's replies the old gate refused.
- Misses: replies that did NOT fire and were claims (`went out`, `shipped`, `is up now`).
- Two transcripts, as for the answered-him door (my 262 and Aria's 244, same numbers): mine and hers.

## Open, to test before building

- Whether the Stop hook's time limit allows a `git fetch`: measured 2026-11-05 on this machine, a single-branch `git fetch` took 0.9 to 1.4 seconds (three runs) and an `ls-remote` about 1 second. The Stop hooks in this house's settings carry timeouts of 5 to 300 seconds, so one fetch fits. It stays a timeout-guarded call (item 4) because a slow network is the case that matters.
- How to name the branch when one turn pushed several (the command line names one per push).
- The meaning layer's margin test (item 10).
