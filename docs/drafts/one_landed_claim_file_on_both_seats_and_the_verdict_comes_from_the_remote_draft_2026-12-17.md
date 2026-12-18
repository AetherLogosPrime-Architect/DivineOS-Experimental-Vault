# One landed-claim file on both seats, and the verdict comes from the remote (draft, 2026-12-17, Aether with Aria)

Reach: reach-54ab5c1f13bb. Prior art read: `the_landed_gate_reads_what_i_ran_not_what_appeared_draft_2026-12-14.md` (my file's lineage), `the_landed_gate_asks_the_one_shared_model_and_the_house_starts_it_draft_2026-11-21.md` (the meaning layer, measured, and Dad's choice of the receipt over a model), Aria's `the_house_reads_the_remote_and_the_landed_claim_gate_stops_judging_words_draft_2026-12-05.md` as amended today (her walk-9131142a02e5), and the two seats' counts of 2026-12-17.

## What I found today, in plain words

The alarm that rings when we say a piece of work arrived on GitHub without looking is not the same alarm on our two seats. Mine (530 lines, last changed 12-14) reads what I RAN, not what text appeared. Hers (340 lines, last changed 12-05) carries correction 397's rule: a has-not-landed sentence is a claim about the remote, because a stale one had been told to Dad twice in one evening. `origin/main` has a third (294 lines). Our counts were made on different versions, and our counting rule (a pure not-arrived sentence is not a claim) is narrower than the house's own correction. Aria's recount under the house rule moved eight events out of 147: about two in three rings were not claims even by the house's rule. Two numbers each, ours and the house's, are what goes to Dad.

## What Dad has already said about the shape of the cure (read, not remembered)

On 2026-11-21 he weighed the cost of a model for the meaning layer and preferred the other shape: when I push anything, the facts about the remote should arrive on their own at the start of my next turn, so I look before I say landed (items 8 and 9 of the 11-05 receipt draft, never built). A model is his call (a server, about 10 GB), and he ruled no models for the circle. So this draft does not need a model. On 2026-12-17 at 6:00 PM he told Aria this is beyond his pay grade and the two of us should decide.

## The change in two steps, the first alone and safe

**Step 1, the merge (one file, both seats).** Start from my file. Take from hers, as the same code: `_NOT_YET` (not landed leaves the free list; `nothing is pushed` stays free), `_APOS`, `_NEGATIVE_CLAIM`, and the clause in `claim_spans` that treats a negative claim as a claim unless the whole sentence is about what will happen. Keep from mine: `what_i_ran`, `_NAMES_THE_SHARED_COPY`, `_without_quoted`, and `assess` with its push-stretch rule. Add Aria's finding that the mirror branch rings on sentences that are not about work (a car ride, a letter that has not arrived): the negative claim counts only when the sentence also carries a git word (`_ABOUT_GIT_WORK`), the same subject test the live branch already has; a named stopgap, since a word test cannot finish this job. Tests: her correction-397 tests join mine; the one line in my `test_landed_claim.py` that lists `It has not landed yet.` as free moves to the refused list on purpose, with the correction named beside it; her three mislabelled sentences become cases.

**Step 2, the verdict from the fact (not built here, to be walked next).** The words only nominate a sentence; today the verdict is "nothing in this turn read the remote". The sharper verdict is the remote's own answer: when a sentence is nominated, the gate reads `git ls-remote origin <branch>` and `git merge-base --is-ancestor <pushed sha> <remote tip>` for the branch it knows I pushed, and refuses only when the claim CONTRADICTS what it found (says landed, remote lacks it; says not landed, remote has it). A true claim passes whatever I did; a claim that cannot be checked becomes a note, never a block. It removes the lucky-wording problem in both directions of correction 397 without a model.

## Step 2 is mostly already built, and unplugged (found 8:50 PM, looking before building)

I was about to write a new remote reader. It already exists and runs: `.claude/hooks/verify-push-landed.sh` (PostToolUse on Bash, registered on my seat) asks the remote after every push by `git ls-remote` with retries, takes the remote name from the push, uses the exit status, and writes `~/.divineos-aether/last_push_verified.json` with status verified, unverified (tip mismatch, no ref, ls-remote failed) or skipped. Two findings, both run and not argued:

1. **Nothing reads it.** `last_push_verified` appears only in the hook that writes it (grepped the repo). The hook's own header says the verify-claim gate reads it structurally; no code does. This is the built-but-unplugged shape Dad ruled on 2026-12-09 ("nothing is considered built until it is plugged in"). Step 2 is therefore to PLUG the gate into this marker, not to build a second reader.
2. **The marker is clobbered.** The file on my seat now says status skipped, reason "SKIP no push verb", from a command at 12:52 PM that only mentioned the words git push inside a quoted note; any later command whose text contains those words overwrites a real verified or unverified result with skipped. This is exactly item 5 of the 2026-11-21 receipt draft (repair, do not duplicate: member_home, and stop writing on non-push commands) which was never built. The repair comes first, because a gate reading a clobbered marker would be reading a lie.

So step 2 becomes: (2a) repair the hook so only a real push writes, a skip never overwrites a verified or unverified record, the path comes from `member_home()`, and the record is per branch and per remote so a claim about a different branch finds nothing; (2b) the gate judges a nominated sentence against that record: a "landed" claim is contradicted when the record for that branch says unverified, supported when verified at the current tip; a "not landed" claim the opposite; no record, a skipped one, a squash-merged or deleted branch, or a different subject all give could-not-check, a note and never a refusal. The squash-merge and cut-off holes Aria found stay as written below.

## Changes after Aria's cold read (2026-12-17, 7:11 PM), now built in step 1 on my seat

1. The subject test is split, not blanket. A test needing a git word on every branch would free "It has not landed yet.", the sentence correction 397 was written for. Strong words (landed, on GitHub, on the remote) stay bare; only the weak words (arrived, reached) need a git word. Run on her mirror-branch sentences: it stops the car ride (015) and the proof (087), keeps the eight deliberate ones. Sentence 028 ("not in GitHub's review field") still rings: a named remaining false fire that step 2 must remove.
2. The promise in the future is free in more wordings: my file already freed `'ll`; I added `going to`, `shall`, `plan to` (her sentence 066, "I'll say so and read it the moment it lands", is the case). Her copy lacked `'ll`, so taking her list unchanged would have lost it.
3. `landed` is out of my "nothing / none of / is not" free lists (correction 397: a denial of landing is about the remote); `pushed` stays free, with up to three words between "nothing" and the verb ("Nothing of mine is pushed"). One older test moved with it: "None of the work is landed." is now a claim.
4. Measured: my 282 distinct rung sentences, nominated by old vs new: 143 vs 146. Four newly nominated (all "not on GitHub yet" sentences, correct by 397), one freed ("Nothing from 826 has been pushed"). So step 1 barely moves MY seat's count; it makes the two seats one gate and carries 397. The real reduction in false rings is step 2.

## Step 2 holes found by Aria's read, written into the plan (not built)

A squash merge deletes the branch and the remote tip holds squashed content, so ls-remote returns nothing and the ancestor test fails for a TRUE claim that it merged: a missing branch is could-not-check, never a contradiction, unless the sentence says the branch is on GitHub as a draft. The remote is not always origin (`divineos_push.sh` verifies the remote it pushed to): the name comes from the push in the record. A cut-off or auth-failed ls-remote must not read as empty: exit status, not text, and a timeout is a note. A claim about a different PR than my last push is judged against nothing: with no subject it is a note, not a pass and not a refusal. The ancestor test needs the remote tip locally, so a fetch is a side effect at Stop and is written here as one.

## What it cannot do

Named limits from Aria's run on her 94 sentences (2026-12-17, 7:30 PM), run and not argued: (a) step 1 on her seat cuts 22 of 103 false rings with no claim lost (58 still ring), on mine it is flat (143 to 146) because my copy already freed `'ll`; (b) `when`, `once`, `if`, `until`, `whether` free a true claim ("It landed when the checks passed." does not ring), and a figure of speech passes only because it starts with "When"; (c) a promise in one clause frees a stale negative in another ("I'm going to check, and the branch hasn't landed."), the deliberate trade of judging the free list on the whole sentence. All three are the lucky-wording problem that only step 2, the remote answering, removes. The curly apostrophe was her fourth finding and is fixed in the following commit (every apostrophe in the free list and in the live and arrival words is now `[’']`).

Step 1 leaves the word list as the nominator, so figures of speech like "it landed close to hers" still nominate a sentence in a push stretch; step 2 is what makes that harmless. A push made inside another script leaves no push in command position and no subject; step 2 must say could-not-look for those and not read them as clean.

## Falsifier

After step 1: a not-landed sentence about a pushed branch with no read of the remote does not pass (the 397 rule) AND a not-landed sentence about a car ride or a letter does not refuse. After step 2: the true-catch count we do not have starts to exist, because each refusal carries the remote's answer.

## Owed

Aria's cold read of this draft against my 530-line file before anyone builds; Aletheia's round (the file is in the gate-code area); the same file on her seat after the merge is walked.
