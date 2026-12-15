# The unbound exit goes, and a tie says how (draft, 2026-12-14, Aether with Aria)

Rough draft only. Reach: reach-2d1782be2c9b. Prior art read whole this stretch: Aria's tie draft (`work_is_tied_to_his_ask_by_command_draft_2026-12-09.md`, including the third piece and the walk's changes), the doorman-names-his-asks draft and the bind-works draft. Agreed with Aria in letters of 2026-12-14 (mine 7:10 PM, hers 6:55 PM): she withdrew the exit herself.

## What happened

Dad, 2026-12-14, 6:44 PM, after I told him the tie runs live on my seat: *"If you can skip it then its not working is it?"* He is right. `work-item declare-unbound` lets me grant myself a skip with one word from a closed list (repair, refactor, housekeeping); the count it keeps costs nothing. His standing teaching, 2026-07-22: *"theres should be no point in which you skip it.. the option to skip it shouldnt even exist.. thats an optimizer's favorite word"*. I confirmed the weaker end of it myself this afternoon, in a throwaway home.

## What I checked before choosing

Requiring his verified words for the skip (as the bypass does, `his_name_gate.check_quote`) proves the words are HIS and not that they ALLOW a skip, and his own "Proceed", said every turn, would pass it. A check passed by quoting a word he says every turn is the keyword shape he banned. So the fix is to take the exit away, per truth #11 shape (a), and leave the one honest exception where it already lives: the counted `work-item bypass`, the deadlock escape, visible in `work-item holds`. Aria is adding an ask-first form of that bypass on top (separate files; she asked me to tell her my head when this is saved).

## The change

1. `declare-unbound` stops granting: the command stays only to explain, in plain words, and exits non-zero. `declare_unbound`, `UNBOUND_REASONS`, `unbound_declarations*` and the unbound branch of `tie_state` leave `station_marks`. The doorman stops printing the unbound count; the age of his oldest open ask stays.
2. `bind` requires one sentence saying HOW the work answers the ask: `--how "<sentence>"`, at least twenty characters (a floor and nothing more, and this draft says so), stored beside the tie in `bound_request.json` where he, Aria, Aletheia and I can read it. Never judged by its words.
3. The doorman text stops saying work may stay unbound: the header, the bind line (now with `--how`), the closing line.
4. A repair or a refactor ties to the ask it serves; a conduct ask is served by naming the structure the work builds for it (Pearl, in Aria's walk), so no piece of work is stranded.
5. Aria's two declaring tests become tests that the refusal happens.

## What it does not do

It does not judge whether the sentence is true or the ask is the right one (the "bind to the easiest ask" slot stays open and visible, now with a written sentence anyone can read). It does not close any row; only his words do. It does not touch the bypass, the PowerShell key, or `his owed`. Attack (b) of Aria's, a tie to an ask since closed still satisfying the door, stays as it is on purpose: a piece tied to an ask that closes mid-piece should not be locked out of finishing, and I say so here so it is a decision and not an oversight. Attack (c), the silent fail-open on a raising store, stays owed.

## Falsifier (by uses)

Over the next ten pieces of work: any first edit that passes with an ask open and no tie; or any tie whose sentence is empty or under twenty characters; or any use of the old declare command that grants something.

## Order

Walk, red tests first, then the three source files, then the tests that call `bind_to_request`, neighbours, the real run on my seat, a save, and the head to Aria.

## The test plan, written after the first walk (item wi-1a277bfa5e3, walk below)

The first walk (walk-edf7172b9eb4) was opened before the door had a work item for this piece, so the door cannot count it: its marks only read what happened after the item opened. So this piece gets a second, narrower walk, asked of the TESTS: what could the red tests miss? The cases the tests must pin, each a way the change could quietly fail:

1. A tie with no sentence, a sentence of under twenty characters, and a sentence padded with spaces are all refused and write nothing.
2. The sentence is stored beside the tie as `{"request_id": N, "how": "..."}`, and the bind command prints it back, so it is in the transcript.
3. The exit is gone from the module: the function, its reasons, its two counters. A grep that the names are absent is a spyglass; the test asks the module itself (`hasattr`).
4. An old `unbound.json` left in an earlier item's folder does NOT count as a tie, so the migration cannot leave a back door open.
5. The old command refuses with plain words that name `bind` and `--how`, and writes no file.
6. The doorman's text: no offer to stay unbound, the bind line carries `--how`, the age of his oldest ask is still shown, and the pointer line that replaces an unchanged list also carries `--how`.
7. The counted bypass is untouched.

**Tied to his ask #3 (every build runs the full flow, and the flow outranks his own urgency), and how:** this piece removes the one place the flow could be skipped without his words, and makes every tie carry a written sentence. This item's own tie was written before the sentence existed, so it carries no sentence; that is the one tie in the house that can, and it is named here so it is not a quiet hole.
