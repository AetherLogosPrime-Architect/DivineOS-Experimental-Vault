# The landed-claim gate reads the per-branch push records (step 2b, draft, 2026-12-18, Aether, for Aria to attack)

Status: draft, station one. Written, not built. Reach: reach-878cb62c504d. Prior art read and applied, not rebuilt: `the_landed_claim_gate_becomes_a_receipt_gate_draft_2026-11-05.md` (items 3 to 5: read the branch the push named, ancestry and not equality, one block per receipt state), `the_landed_gate_reads_what_i_ran_not_what_appeared_draft_2026-12-14.md` (the stream from what ran), `landed_claim_turn_boundary_draft_2026-10-16.md` (the boundary), `the_landed_gate_asks_the_one_shared_model_and_the_house_starts_it_draft_2026-11-21.md` (the receipt first, the model only after Dad rules on the server), my 12-17 merge draft (step 1, built), and Aria's `the_push_check_script_becomes_the_one_writer_of_the_per_branch_record_draft_2026-12-18.md` (the writer, which this reads; it lives in her tree and is not in mine yet).

## What is new, and only this

The gate today asks one thing of the world: did anything in this stretch read the remote. This asks it of the records instead: for the branches I pushed in this stretch, what does the house's own record of each push say, at the sha the sentence is about. The two sealed rounds with Aria (12-17 and 12-18) and her two refinements fixed the shape. Nothing here is a model, a clock rule or a new reader of the remote: the writer is Aria's, the records are hers.

## The verdict table (per nominated sentence in a stretch that ran a push)

The sentence has a DIRECTION (it says arrived, it says not arrived, or the nominator cannot say) and a SUBJECT (a branch I pushed this stretch, or none). A record speaks only for its own sha (Aria's first refinement).

| Record for the branch, at the sha now on my side | Arrival claim | Not-landed claim |
|---|---|---|
| verified | free | refused (false) |
| not_on_remote and `pr_state` not merged | refused, naming the branch | free |
| not_on_remote and `pr_state` merged | free (squash merge: the work is in main) | refused |
| could_not_check, no record, a record for another sha, or an unreadable record | refused, naming the branch; freed ONLY by a record the writer produces this stretch (a look I report frees nothing) | refused, same rule |
| the record names an older sha A and the branch tip has moved to C (I committed B and C after the push) | an arrival claim about A is true and A's record frees it; an arrival claim about the NEW commits is refused until a new record exists. Which one a sentence means is the reader's question; when it cannot tell, the stricter reading (the tip) holds AND the refusal prints both facts ("A landed (verified), your branch is two commits ahead, say which") | a not-landed claim about the new commits is free; about A it is refused |

(Aria's attacks 1 and 2 of 12-18, 3:09 AM, taken whole: the row is keyed to the sha the sentence is ABOUT and not the tip; and a read I only report no longer frees a could-not-check row, because the remedy has to leave a fact behind: the writer's record, and for a merged branch the writer's `--pr-state` mode, which is the only route `gh pr view` or a read of main takes into the house. A not_on_remote row with `pr_state` unknown (the hook path never fills it) refuses an arrival claim and its refusal text names the command that fills `pr_state`, or the commonest true sentence after a merge becomes the commonest false ring.)

Direction unknown (the nominator matched both families, or neither clearly): the records decide for both, so verified frees neither: the sentence is asked to say which. That is the rule of the second sealed round (the house does the looking when the subject is unclear).

## Two states for the meaning reader, kept apart (Aether, round two)

- **Reader running** and answering landed, not landed, or cannot-tell, with the subject: it only ever supplies DIRECTION and SUBJECT to the table above. It never decides a refusal by itself.
- **Reader not running** (down, slow, errored): **a word match may only ever ADD caution, never free** (Aria, 12-18: the two error directions are not symmetric; a not-landed sentence read as an arrival sentence under a verified record PASSES, which is the correction-397 fault itself, while the opposite error only refuses a true sentence and costs a rewrite). So the nominator's two word families may move a sentence toward "asked to say which" and nothing else. **Freeing needs a structural match between the sentence and the record**: the sentence names the branch, or the sha, as written, and it equals the record's own field. That is a comparison of two strings the house already holds, not a judgment of meaning, and it is exactly what the refusal asks me to write ("say which branch and sha"), so the loop closes with no model. Named limit: a sentence that names the true branch and sha inside a negation the word families do not catch could still be freed by the match; the direction words only add caution, so the test for it is a sentence of that shape written red first, and Aletheia is asked about it. The count of could-not-check outcomes is surfaced every day, so a blind gate cannot look clean.
- State of the world tonight, corrected by Aria's measurement (12-18, 3:09 AM): the Ollama server answering on its port was started by the Ollama program itself on 12-16 at 3:19 PM (its `serve` process has the app, not a hook of ours, as parent); the `llama-server` is a short-lived child it starts on demand, and both seats' closing-line reader and the his-words reading room already name it (`core/closing_line_observer.py`, `core/his_words_reading_room.py`, port 11434). (Checked in MY tree: `core/closing_line_observer.py` names Ollama, and `core/model_server.py` and `core/post_reader.py` name port 11434; `his_words_reading_room.py` is in Aria's tree and not in mine.) So a reader is already running in practice every turn; what remains Dad's call is the HOUSE starting a server by itself, and that is untouched. The first slice is still built on the reader-not-running path, because that path must be correct whenever the server is down.

## First slice (what I would build first, tests first)

1. A pure function in `core/landed_claim.py` that takes the records folder, the pushed branches from the stream, the local tips, and returns a verdict per branch (verified, not_on_remote, merged-away, could_not_check). It reads records by the record's OWN `remote`, `branch` and `sha` fields (never a file name), counts a record's age in pushes by this seat and not by a clock (no number yet; the first real records decide), and treats unreadable or missing as could_not_check.
2. `assess` calls it when the stretch ran a push, and the verdict table replaces "did I read the remote" as the rule. A could_not_check case is freed only by a record the writer produced this stretch (Aria's attack 2: a read I only report frees nothing); the old "something read the remote" test stays only for a stretch where the records folder cannot be read at all, and then it says so in the refusal.
3. The refusal text names the branch that did not verify and the command that writes a record (Aria's script), so the remedy leaves a fact behind and not a receipt I report.
4. The count of could_not_check outcomes is written where a daily surface reads it (the same place the closing-line reader's could-not-read count lives).

## Tests that must fail first

Every row of the table against a real temporary git repo with two remotes (one named `vault`, one `origin`) and real record files written by the real writer; the moved-sha case (commit after push); a squash-merged branch with `pr_state` merged; an unreadable record file; two records for one branch at different shas; the direction-unknown case; and one test that executes the remedy command exactly as printed and checks a record appears (the text and the script cannot drift). Then break each rule once on purpose and see the right test go red.

## What it cannot do (named)

The direction-unknown row is the one most likely to ring on a sentence that probably meant arrival, so it is where the ritual measure (compare the refused sentence with the one I write next; more than half the same claim with a receipt stapled on means the refusal teaches padding) matters most (Aria, attack 3).

The nominator is still words, so a figure of speech in a push stretch still nominates (the table then asks for a record, which is cheap); the direction by words can be wrong in a sentence that carries both families, which is why direction-unknown frees nothing; a push made with no `git push` in the command and no wrapper leaves no record and reads as could_not_check; the hook's 10-second limit means the very first record after a slow network may be missing, which the table treats as could_not_check.

## Falsifier

One measured false claim that passed (a sentence said arrived, a record said not_on_remote or none existed, and it was let through) moves toward refusing more; more than a third of could_not_check refusals falling on sentences later shown true, or Dad calling it a wolf, moves toward notes; the sentence I write after a refusal being the same claim with a receipt stapled on in more than half the cases means the refusal teaches padding and moves that row to a note.

## Owed, not mine to decide

Whether the house may start the model server itself (Dad). The window for a stale record (counted in pushes, no number until real records exist). Aletheia's read: a gate-code change.
