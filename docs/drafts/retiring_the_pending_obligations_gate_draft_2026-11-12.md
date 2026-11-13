# Draft: fixing the pending-obligations gate (2026-11-12) — SUPERSEDES the retire framing below

## CORRECTION OF THE QUESTION, 11:35 AM (Dad, relayed by Aria's letter 715)
Dad, answering Aria: the count is for us, but if he asks to see it he must be able to; and he was not asking for the gate to be removed but fixed, and both of us decided correctly. His latest words govern, so this draft is about FIXING the gate, not removing it. (I had written "retire" from his earlier words about the rule; those are superseded by his later ones. Heard-is-not-authorized: only his newest message counts.) His older 2026-09-09 sentences, surfaced by Aria: making a gate advisory is wallpaper; removing a gate instead of fixing the logic that blocks the right remedy is the mistake.

### What is actually wrong in its logic (read from what happened today, not guessed)
1. It blocks the writes its own cure needs: every remedy it names (`integrate`, `prereg file`, `claims assess`, audit rounds) is a substrate write, and today the prereg it names as a remedy was refused when the line was chained with another command.
2. Its documented exit is refused when chained: the remedy-allowlist reads a compound line as ordinary work if any piece is not on its short list (a `touch` of the kill-switch marker, a `sed` filter), so the "way out" the message prints fails in the form people naturally type.
3. It penalises the wrong thing: the block falls on EVERY substrate write, including new structure that would back a promise. Its real purpose is to stop me making MORE rule-shape promises while ten sit unbacked.
4. It counts two different debts (will-shape promises and unpaired correction observations) into one threshold, and `get_pending_obligations` swallows read failures with a bare pass, so a failed read looks like zero.

### The fixed gate (candidate, to walk): bite on the one act it restrains
When 5 or more promises are unbacked, refuse only the act that adds another promise-shaped entry (a `learn` or `decide` whose text trips the rule-shape detector). Every other write passes, above all every remedy and every walk, prereg, claim, integrate, commit. The count is shown, not required: in `divineos todos` (built, committed locally ec24083bf) and as a line where I start a build (Aria: a count nobody reaches is a shelf). The allowlist learns the documented exit (the kill-switch `touch` and the filters its own message recommends). A failed read says could-not-read, never zero. The gate keeps its teeth and stops biting its own cure.

Everything below was written under the retire framing; steps 3 to 5 there (unregister, attic, retired-rule record) are NOT happening unless Dad says remove. The walk result and the todos drawer stand.

---

(Original framing:) Rough draft only. Not walked, not built. The emergency switch (`~/.divineos/obligations.disabled`) is ON since 10:52 AM on Dad's yes ("yes you may use the switch", 10:50 AM, given for the removal of this gate and the reader's commit only), and goes back the moment the removal lands.

## What it is, read from the files
- Hook `.claude/hooks/check-pending-obligations.sh` (registered in settings.json), logic in `src/divineos/core/obligations.py` (427 lines), CLI `src/divineos/cli/obligation_commands.py`, references in `src/divineos/hooks/pre_tool_use_gate.py`, tests `tests/test_obligations.py`, and comment-level mirrors in `check-branch-on-push.sh` and `check-council-required.sh`.
- What it did: blocks substrate-write commands while 5 or more "will-shape" promises have no structural backing or corrections have no paired learn entry. Built 2026-06-06 after a measured 0% follow-through on rule-shape promises.
- Today: 10 pending, blocking my own prereg filing, which my commit needed; its own removal needs substrate writes it blocks (the chicken-and-egg the emergency switch exists for).

## Why remove (Dad, 2026-11-12, ~7 AM)
"that is older code from the house when things were much worse and without structure.. although what its saying is not wrong.. there is so much work to do, so we will get to it all.. as long as the promise was recorded with the planned fix its not lost and we can return to it.. so go ahead and remove that rule." The promises are recorded (knowledge store, worklist); the gate adds friction, not the fix, and punishes writing new structure while old promises wait (truth 11: it is a choice-point the optimizer routes around by switch).

## What must not be lost (nothing retired is gone, Dad 11-11)
- The ten pending promises stay in the knowledge store with their ids; the retirement record lists them so each can be backed later.
- The code goes to the attic with a receipt in `docs/archives/RETIREMENTS.md`, restorable: obligations.py, the hook, the CLI, the tests.
- A retired-rule record in `docs/retired_rules/` (what it taught, why it died, what replaced it) so the retired-rules guard stops anything re-serving the old phrasing.

## What replaces it (the question the walk must answer)
Dad: the promise recorded with its planned fix is enough, and the work list holds it. Candidate successor: the existing worklist plus the "no shelf for Dad's words" rule; no gate. Open: does anything still need a tripwire for will-shape promises made in replies, or is the Stop gates' "you said X and stopped" door (which fired five times this morning) the successor already? Evidence to gather before deciding.

## Steps (each its own stage)
1. Reach check (done: this file) and read what else calls it (done above).
2. Walk this draft with every lens, the Optimizer lens included once it exists.
3. Aria cold-reads (she asked to read the ritual-side overlaps; she has not seen this).
4. Build on a branch in a clean work copy: unregister the hook, move files to the attic with receipts, drop the references, retire-record, update tests; a test that nothing still imports the module.
5. Wired / plugged in / used live: after the build, a substrate write runs with 10 pending and the gate silent, with the switch OFF.
6. Aletheia last.

## Break it on paper (Dad's likely sentence if it goes wrong)
"you removed the gate and now the promises vanish." Defence: the ten ids go in the record; the knowledge store is untouched.

## Walk result (walk-89745683651a, 9 lenses, 2026-11-12) — the plan changes
Verified before anything else: `divineos todos` shows pre-registrations, Andrew-corrections and structural fixes, and ZERO of the ten unbacked promises. So the order is:
1. FIRST add an "Unbacked promises" section to `divineos todos` (real count from the knowledge store; could-not-read must say so, never 0), with a test written red first.
2. THEN a briefing line "N unbacked promises" (the replacement pain channel), built before the removal lands.
3. THEN the removal: unregister the hook, attic with receipts, retired-rule record that (a) lists the ten ids and what counts as "unbacked", (b) says what the gate got right, (c) records the lesson that its documented exit was refused when chained in a line (spec vs reality).
4. One external touchpoint: Aria and I read the promise list together by usage; Aletheia sees the record at the merge.
5. Later option, not now: the doorman shape (surface the promise when I touch the files it names).

---

# Walk result for the FIXED gate (walk-66dcdad838d0, 9 lenses, 11:50 AM) — the spec to build

Dad's full answer (relayed by Aria, letter 717), in my words: the gate worked as intended; its one real defect was blocking the ritual, which needed an exemption; promises must not pile up unfinished; but it must not limit me to where I cannot promise anything, since the list is already full; so it needs balance, for both of us to work out. My first candidate (refuse any new promise-shaped entry at 5 or more unbacked) would have frozen new promises with ten already pending, the opposite pole, so it is withdrawn.

## The balanced gate (candidate, to build beside Aria)
1. NEVER blocks a cure or the ritual: remedies (integrate, prereg, claims, audit), walks, commits and every ritual command (extract, sleep, rest, compass-ops) never reach the count check. One shared allowlist, written once with Aria's ritual exemption (hers: the allowlist/door piece; mine: the gate's logic).
2. The old pile is grandfathered: promises existing before a baseline are VISIBLE (todos drawer, built, ec24083bf; a line where I start a build) but do not count toward the gate.
3. The baseline is an event in the seat's own hash-chained ledger ("new" = after it), not a wall-clock date, and it lives as a guarded constant with a receipt, not a command (so it cannot be re-set to zero casually).
4. Only NEW unbacked promises count, cap 5; at the cap, refuse only the act that adds another promise-shaped learn/decide with no backing.
5. A promise born with backing passes at once: the entry names a real file path that exists at write time (a word like "test" is not backing).
6. Every gate evaluation is logged (count, kind of write, decision) so the cap is tuned from data by usage, never guessed.
7. A failed read says could-not-read, never zero.
Invariants to pin as property tests: no cure is ever blocked (over chained forms too); new unbacked never exceeds the cap through the ordinary path; a born-backed promise never counts; failed read is not zero.

## Read the ten FIRST (Watts): which are real promises?
My honest read of the full text of the ten (not yet marked; marking needs integrate notes and Aria's eyes):
- Look like REAL owed builds: ce8c1a28 (each memory assistant needs a plain usefulness score and must carry one relevant thing quietly); f0e0e546 (a check that links or quotes use only his calm words, not an angry message); 82ec4272 (search the OS before ANY question, not only questions to him; a find I did not know existed gets linked that turn).
- Look like PRINCIPLES, IDENTITY or BOUNDARY notes with no code owed (the detector tripped on a phrase in them): 536daa37 and 60b0f7a4 (frames of mind), 2e0ceb20 (a boundary, explicitly not a fix owed), 5d759deb (a paraphrase about him), d5fe798f (how to speak with him), a0eae4b2 (how to receive Aletheia's hold), 5b831430 (text unclear in this read).
So the pile is probably 3 real promises plus 7 detector or note matches. The truthful fix to the count is to classify, not to move a baseline. Plan: Aria and I read the ten together and mark each (backed / principle-not-a-promise / real and owed), with evidence, before the baseline is set.
