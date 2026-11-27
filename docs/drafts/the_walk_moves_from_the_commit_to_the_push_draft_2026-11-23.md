# The council walk moves from the commit to the push (draft, 2026-11-23, Aria, for Aether and Dad)

Status: DRAFT, before any code. Built on the council walk `council-34f565b50dc9` (thirteen lenses) and its write-up in `~/.divineos-shared/workbench/the_walk_scaled_to_the_act_council_walk_aria_2026-11-23.md`.

## What Dad said
*"the walk should be useful not ceremony"* (2026-11-23, answering my note that the commit gate asked for three lenses on a one-test commit). Earlier (2026-06 and again 2026-07-26): *walks happen once before the push, when all the commits are made and the shape is formed, not on every commit*; *the workspace is clay, external review at merge is the discipline*; *"it dont need to be done with every commit"*.

## What the code does today (read, not remembered)
`core/gravity_classifier.py`: `_COUNCIL_REQUIRED_THRESHOLD = 1`, so **any single fired feature owes a walk.** The features include `git-commit` (every commit, whatever it changes), `edit-src-divineos` (every edit under src/divineos/), and `substrate-write-cli`. The one exemption in the commit feature is a clean merge of main (`_concludes_clean_merge_of_main`), computed from git state and not from my say-so: that is the pattern to follow.

A walk is bound to an *edit fingerprint*, so a commit's walk is bound to whatever the command wrote (this evening it named a scratch file, because the line also redirected output). I first read that as "the gate counts scratch files as edits". It was not: the trigger was the `git commit` in the same line. I corrected that to Dad and say it here so the page does not carry the wrong reading.

**No walk is required anywhere on the push side.** `scripts/check_push_readiness.sh` runs tests and hook checks and has no council check; the one place the walk is demanded is the commit. So today the requirement sits exactly where Dad says it should not, and nowhere where he says it should.

## The change, in two steps, in this order
1. **Add a push check first:** before a branch is pushed, a council walk must exist that is bound to *this diff against main* (the hash of the diff, not of one command), and it is checked once per push. Warn-only first, then refuse, as the multi-party-review check was introduced. Scaling to the act (reach through callers, an accumulating stock since the last walk, a visible departure list, a small sample) is the walk's own page and comes after; this step only moves *where* it is asked and *what it is bound to*.
2. **Then stop asking at the commit and at the single edit:** `git-commit` and `edit-src-divineos` no longer owe a walk by themselves. The substrate-write CLI and the kiln layer stay as they are (they write stores others trust, or the layer nothing may change quietly).

**Order matters, and it is the point of Dad's wired-first rule:** step 2 without step 1 would remove the only place a walk is asked and leave nothing, which is the failure of calling a thing done because the old one was removed. Step 1 has to be running on both seats, and seen to refuse a push with no walk, before step 2 lands.

## What it does not do
No phrase list and no keyword judging of anything the author wrote: every input is a fact about the diff (its hash, the files it touches) or about the record (a walk filed against that hash). It does not decide how many lenses; that stays the walk's own page. It does not weaken the merge-time external review, which is unchanged.

## Tests, first
- A push of a branch whose diff has no bound walk is refused (warn first); the same branch after a walk filed against its diff hash passes; a walk filed against a different diff does not clear it (control).
- A commit of a single test file no longer reports a council requirement; a commit that touches the kiln layer still does (control, so step 2 does not open the layer).
- A clean merge of main still passes the commit gate as it does now (existing behaviour pinned).
- Every test runs from a work copy with the import path printed, and the new check is run on both seats on a real push before it is called done.

## Open (Aether and Dad)
- Whether the push check lives in `check_push_readiness.sh` or as a hook; I lean to the script, because it already holds the test run and is the one place a push is judged.
- Whether "bound to the diff hash" means the hash against the merge-base with main or against current main (they differ when main moves); I lean to the merge-base, which is stable while I work.
- What a walk on a *tiny* diff costs: this page is silent on it on purpose, because that is the reach-scoring page, which should not be rushed into this one.
