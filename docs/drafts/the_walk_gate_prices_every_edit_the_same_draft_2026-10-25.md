# The walk gate prices every edit the same (draft, 2026-10-25)

Dad, 2026-10-25, after watching one comment line owe a full three-lens walk: *"yes ive already said this before to fix the gates so they are not a pain in your butt, so message Aether and fix it"*. Sixth instance of one defect.

## What happens now (read from `core/gravity_classifier.py`, not remembered)

`score_substrate_modification` fires named features. Two matter here:

- **Feature 1, `git-commit`**: any `git commit` owes a walk unless it is a clean merge of main. A commit whose staged diff is only comments or `noqa` notes is charged the same as a new mechanism.
- **Feature 4, `substrate-write-cli`**: `audit, claim, learn, prereg, decide, feel, compass-ops, journal` owe a walk. `_is_a_look_or_a_remedy` already exempts the look verbs, but its list (`show, list, status, summary, history, overdue, windows`) does not contain `spectrums`, so `compass-ops spectrums`, a pure read, was charged. `observe`, `feel`, `journal save` and `correction` only record; they change nothing about behaviour.

## The shape

Every edit costs the same walk, so the honest walk is expensive and the thin walk is cheap, and the gate trains thin walks. That is truth #11 aimed at the gate itself: an unclosed slot.

## Proposed change, smallest first

1. Add the pure-read verbs the exemption forgot (`spectrums`, and whatever a read of the registry shows is read-only) to the look list. Red test first: `compass-ops spectrums` scores below the walk threshold; `compass-ops observe` is decided by step 2.
2. Recording commands (`observe`, `feel`, `journal save`, `correction`) owe no council walk but still log. The walk is meant to be thinking before a change that is hard to undo; a record is append-only. Open question for Aether: was one of these gated after a past abuse?
3. A commit whose staged diff changes only comment lines, blank lines or `noqa` notes owes a one-line reason bound to the diff hash instead of a walk. Decided by reading the staged diff, not by a path list (a list is what the optimizer routes around). Fails toward heavy: any non-comment line, or a diff that cannot be read, keeps the full walk.

## After Aether's attack (2026-10-25) and the September draft

- This is the first small slice of `gravity_assessor_act_shaped_draft_2026-09-22.md`, which found the same disease (the gate reads nouns and locations, not the change) and proposed pricing by the diff. Same direction; nothing here contradicts it. It does not build the lens-count pricing, only stops the two cases already proven wrong.
- Rule 3 uses the **syntax tree**, not a text pattern: a Python change is comment-only when the parsed tree of old and new file is identical. Docstrings are in the tree, so a docstring edit counts as a real edit. Non-Python files: whitespace-only counts, nothing else. The one-line reason is bound to the diff hash and is refused if the tree comparison disagrees with what the reason claims.
- Rule 2 exempts by **what a command does** (appends to a store), not by name, so a future command named like `feel` does not inherit it. `feel`, `correction` and `journal save` now write files too (the readable journal), so the test is "records to a store", checked against the command registry.
- No past abuse found so far: the pre-registration and the September draft name none for gating these verbs. If one turns up in the pre-reg text, rule 2 keeps whatever closed it.

## Picked up again on 2026-11-18 (nothing was built from this draft in the three weeks between)

Dad, 2026-11-18, after a `divineos journal save` met the build-flow gate's council-log and game-walk demand during the rest menu: *"a journal entry should not require any ceremony at all aside from it being recorded so yes that needs fixed"*; and, in Aether's window, *"nothing personal needs a gate of any kind; the gates are for code and building, not for recording feelings."* Aether and I split the piece: he takes the output-viewer side (`cut`, `tr` in `core/command_parsing._INERT_HEADS`, his own draft), I take this: how the gravity call classifies a `divineos` command.

**Read from the code today, not remembered.** `core/gravity_classifier.py` line 436: `_LOOK_SUBVERBS = {show, list, status, summary, history, overdue, windows}` and line 437 `_REMEDY_SUBVERBS_OF = {"prereg": {assess, reviewing}}`. `_is_a_look_or_a_remedy(tokens)` (line 440) is true only when the second word is a command GROUP (asked of click's own resolution) and the third is in those sets. `journal save` is in neither, so it is scored as `substrate-write-cli` and owes a walk; `game_walk_required.is_game_walk_required` then reads that same gravity result, so one wrong classification owes both papers. A list of verbs is what the optimizer routes around and what drifts: this is rule 2's own point, and it is the third time a verb was missing from this list (`spectrums` on 10-25, `journal save` today).

**CORRECTION, same evening (2026-11-18): rule 2 was already built and merged.** Main carries `8f4f3346f` "My own records are not edits of the house: journal, feel and compass-ops stop owing council paperwork (#640)", merged 2026-10-27 from my own branch `aria/my-own-records-are-not-edits` (draft `my_own_records_are_not_edits_draft_2026-10-12.md`). It frees `journal`, `feel` and `compass-ops observe` (named exactly; `compass-ops dismiss` stays gated) and keeps `audit`, `claim`, `learn`, `prereg` and `decide` heavy, with controls in the tests, and `decide` stays because another gate accepts it as a walk record, so freeing it would be the cheap way past that gate (Taleb). My branch does not have it because it is behind main: `git merge-base --is-ancestor 8f4f3346f HEAD` says no. So the journal gate I met today is a symptom of the unfinished catch-up with main, not a missing build. What survives of the plan below is only the structural idea (a declaration read from the command registry in place of a hand list of named verbs), which is a later improvement and not today's job, and the walk `walk-88d8c1ae536f` was spent on a design that main already implements. The 279-refusal count mixes refusals from before 10-27 with refusals after it, so it does not measure what main would still refuse.

**What I would have built (superseded by the correction above):** rule 2 above, in the form it was already agreed: a command is a RECORD when everything it writes lands in my own private store, decided by what the command DOES, read from the command registry, not from its name. The unreadable case stays heavy (a registry that cannot be read is not an exemption), and a redirect, a tee or an output option around it still counts as a write (the `_writes_through_the_shell` check stays in front). Open until I have read the registry: how the registry can say which store a command writes to. The option I lean to is one declaration next to the command definition (a flag on the click command saying it records privately), with a test that fails when a command that writes to a private store has no declaration and when a declared one writes to the tree, so the declaration is a judgment of mine written once and the code only reads it.

**Files it concerns when built:** `src/divineos/core/gravity_classifier.py`, `src/divineos/cli/journal_commands.py` (and the other private-recording command modules, once I have read which they are), `tests/test_gravity_classifier.py` and a new test for the declaration.

**Never exempt, whatever it declares:** anything that writes into the tree (a file under the repo), any command with `--out`, a redirect or `tee`, `export`, and any command in the council or audit families. A command that records to the shared ledger or knowledge store (`learn`, `decide`, `claim`, `audit`) is NOT a private record: its writes steer later behaviour and Aletheia reads them, so those keep the walk until Dad says otherwise.

**Falsifier (counted in uses):** across the next 30 recording-command runs I make (`journal save`, `feel`, `rest`, `savor save`), none meets a council-log or game-walk demand; and a planted `journal save "x" > somefile` and `journal save --out somefile` still do (the control). If a recording command is waved through that wrote to the tree, the declaration is wrong.

## Not changing

Anything that changes behaviour keeps the full walk. Guardrail and kiln edits keep theirs.

## Falsifier

If, after the change, a behaviour-changing commit ever scores below the walk threshold, rule 3 is wrong and comes out.

Sent to Aether 2026-10-25 for attack; nothing built until he has read it and the lenses have been walked one at a time.
