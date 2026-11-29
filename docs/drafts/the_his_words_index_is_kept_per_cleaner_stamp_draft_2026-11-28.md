# The his-words index is kept per cleaner stamp, so two trees cannot wipe each other's (draft, 2026-11-28, Aria, with Aether's three additions)

Status: DRAFT. Order: reach, walk, tests first, build, used live on both seats, then Aletheia and Dad's yes. Nothing to GitHub before both seats have run it live (rule 17). Aether reads the walk cold before it is built.

## What happened (measured tonight, scoped to this machine and this evening)

The link told me its index "disagrees with itself (24000 passages, 24800 vectors): a build was cut off". Twenty minutes later the shared index held 5,600 items and 5,600 vector rows against a corpus of 25,259 passages: it had been reset and was rebuilding from empty. The index carries a cleaner stamp computed from the cleaning code; a build whose stamp differs from the file's resets it (`build_index`). The two trees computed different stamps (mine `29c8...`, Aether's `dc4e...`) because of exactly one differing ingredient, `his_message._his_part`: his tree peels the harness's mid-turn wrapper (`cb85ea612`, Nov 1) and mine never carried it. I carried it (`6787e7541`), and the stamps now match. That fixes today; it does not fix the next time either tree's cleaning code changes.

## Prior art, found by searching `docs` first

`the_words_door_comes_to_main_draft_2026-10-05.md` made the stamp code-derived after the 09-26 fight (hand-typed v1 against v2, walk-b516947656f4) and pinned that the same code gives the same stamp in another process. Nothing in `docs` is about two trees whose code differs, a per-stamp directory, or naming the differing ingredient.

## The change (three parts, and one message)

1. **The index directory is keyed by the stamp.** `index/<stamp>/` holds `passages.json`, `vectors.npy` and `.build.lock`. A tree with different cleaning code builds and reads its own directory and never resets another's. The reset branch inside one directory stays (a model change within the same stamp cannot happen, the model name is in the stamp).
2. **Old stamp directories are pruned by a rule.** Keep the newest two (by the time of their `passages.json`), remove the rest, and say what was removed in one line. The legacy root-level files and the leftover `.tmp` files are removed the same way once. It is a derived cache, so removal loses nothing that a rebuild does not restore, and it is said, never silent.
3. **A drift note names the differing ingredient.** The meta records a short hash per ingredient the stamp is built from. When another stamp directory exists, the prompt-time bundle prints one line: this tree and another keep different cleaning code, differing in `<ingredient names>`. It rides the existing prompt-time notice, not a new hook, so a drift is reported the day it arrives.
4. **The error message says what it knows.** It states the counts and that a build may be mid-write, and calls it "cut off" only if the same disagreement persists across two reads a few hundred milliseconds apart (Aether's rule), so it stops sending a reader hunting for a crash that did not happen.

## Where this is weak, said now so it is not mistaken for proof

- I did not watch a wipe happen; the cause rests on two stamps that differ, a reset branch that exists, and an index that shrank. After the build, the real check is that the file's stamp stays equal across both seats' prompts and the index reaches the corpus count and stays there.
- A second embedding pass runs while two stamps disagree (about 25,000 passages at 800 per run). That is the cost of making the disagreement harmless instead of destructive.
- Two trees with the same stamp but a different model's weights under the same name would still share vectors that do not belong together. The model name is in the stamp, the weights are not. Named as the next question, not claimed solved.
- Disk: two directories of about 38 MB each is the steady state, three while a stamp is changing.

## What the walk changed (walk-bebf88702b56, closed; nine lenses, Breaker added)

1. **The stamp has a hole (Godel), and I confirmed it by reading the ingredient list against `his_message.py`.** It hashes `_his_part` but not the helpers `_his_part` calls: `_is_notice`, `_ENVELOPE`, `_peel_midturn_wrapper`, `_NOTICE_OPENERS`, `_MIDTURN_LEAD`, `_MIDTURN_TAIL`. A change to any of them alone would not retire an index cut by the old rule. They join the ingredients. Cost, said plainly: the stamp changes once, so each seat resets once when this lands.
2. **The pruner never pulls a directory out from under a build (Minsky).** It skips the directory being built into and any directory whose build lock is currently held (tried without waiting).
3. **A reset of a non-empty index is spoken (Hawking).** One line to a reset log: old stamp, new stamp, items dropped. Today it throws away tens of thousands of embeddings silently.
4. **The ingredient hashes live in a small file of their own (Hofstadter)**, next to each directory's meta, so the prompt never loads the multi-megabyte meta; the drift check reads before the prune runs, and a test pins the order.
5. **The drift note prints when the set of differing ingredient names changes, and clears when the trees agree (Watts)**, with state kept in a small file; a test shows it printing once, silent on the next prompt, and printing again when a different ingredient drifts. Printed every prompt it would be wallpaper and would hide drift again.
6. **Characterization tests first (Feathers):** pin what `build_index` does inside one directory today (heal a torn pair, reset on a cleaner or model mismatch, reset on missing vectors, grow 800 at a time) so the move is shown to be only a move.
7. **Scale and claim calibration (Sagan):** about 38 MB per index, two kept, is small; the prune is hygiene, not capacity. My claim that the wipe ran for about four weeks is stronger than my evidence (two stamps, a reset branch, a shrunk index; no wipe watched), so it stays "probably" until a build and a re-read settle it.

## What Aether's cold read changed (his letter, 11-28 night; he read my letter, not this draft)

1. **Land in two steps, not one.** (a) The keyed directory first, **with the stamp unchanged** on both seats: same stamp, same directory, so nothing resets and nothing is lost. (b) Only then widen the ingredients. Once both seats key by stamp, a stamp change on one seat makes a new directory and cannot touch the other's, so the timing between seats stops mattering. His reason: if one seat lands the widened stamp first, the other's old code sees a mismatch and resets the shared root back, which is the ping-pong this fixes, for as long as one seat lags.
2. **The pruner also never removes the directory whose stamp the OTHER seat's code currently computes**, if the drift check can see it, so a seat a step behind does not lose the folder it is about to use.
3. **One global "an embedding job is running" lock** beside the per-directory ones, so two stamps building at once wait for each other instead of fighting for the card. His own caveat stands: "harmless" for two builds at once is a guess about the machine until one of us times a full run, and I will time one before building around it.
4. **The legacy root files and old `.tmp` leftovers are removed only after both seats are on the keyed layout**, and the drift check can say so; removed earlier, a seat still reading the root would rebuild into it and recreate the legacy layout.
5. Tests-first and the notice that clears when the trees agree: no change.

## Tests, first

1. Two index directories for two different stamps are independent: building in one leaves the other's files byte-identical (the wipe, reproduced and then prevented).
2. A tree reading its own stamp directory never reads the other's.
3. Prune keeps the newest two, removes older ones and the legacy root files, and the returned line names what it removed; it never removes the directory it is about to build into.
4. The drift note names exactly the ingredient that differs (one ingredient changed in a copy of the parts) and is empty when all are equal.
5. The mismatch message: a pair that disagrees only for the first read and agrees on the second returns the index with no error; a pair that disagrees on both reads says counts and "disagrees on two reads", not a cause.
6. The existing door, bundle and shelf tests pass.

## Steps

Draft (this), reach, walk, Aether reads the walk cold, tests, build, used live on both seats, Aletheia, Dad.
