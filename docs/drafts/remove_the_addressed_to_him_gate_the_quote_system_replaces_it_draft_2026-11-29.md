# Remove the `addressed_to_him` Stop gate; the quote system replaces it (2026-11-29)

Status: draft, nothing built. Dad's ruling, 2026-11-29 (about 2 AM): "oh well you can just remove it.. we have the quote system"; the problem was my quoting his words back to say I understood them (indistinguishable from parroting), and the quote system (his earlier words set in a box, then me speaking in my own words) does that job and more, "so no more false firings". He asked me to bring it to Aria; this is the written walk-in.

Prior drafts that touch it, read for this: `the_mirror_gate_reads_his_typing_not_his_pastes_draft_2026-11-14.md`, `the_gates_that_felt_like_a_trial_each_gets_a_plain_note_draft_2026-11-23.md`, `four_doors_make_the_line_of_stops_fold_three_into_the_one_door_draft_2026-11-17.md` (grep hits; the first is the history of its last patch, which this removal makes moot).

## Why it goes (the evidence is in the code's own comments)

It decides by shared words between his message and my reply (`reflect`, `_distinctive_stems`, `answered_in_own_words`). That is the shape rule 15 names: a verdict by which words appear. Its own docstrings record the bills: eight false blocks in one night (2026-11-05), two refusals of replies answering "read it..", a restart's memory index read as his message, a reply discussing a post he had pasted refused twice, and on 2026-11-29 three misfires on my own-words practice replies plus going over its 4 s budget. Each repair added another carve-out (tagged pastes, one refusal per message, "cannot judge" states). Whack-a-mole by construction.

## What I read

- `hook_surfaces.py` 1236-1795: `_last_user_text`, `_is_machine_text`, the refusal-slot helpers, `_echo_verdict`, `his_standing_verdict_surface` (beside it, never refuses), `addressed_to_him_surface`; registration at about 3758.
- `hook_order.py`: "addressed_to_him" in the Stop / APPEND_TEXT group.
- Other users of its parts (grep): `lepos_channel_reflect.py`; tests `test_addressed_to_him.py`, `test_addressed_to_him_ignores_pasted_blocks.py`, `test_a_reply_that_shares_a_word_is_never_blocked.py`, `test_answered_not_echoed_falsifiers.py`.

## The change (one removal, nothing else)

1. Stop registering `addressed_to_him` and remove its `hook_order.py` row, so the table and the registry agree.
2. Delete `addressed_to_him_surface`, `_echo_verdict` and the refusal-slot helpers (`_last_refusal_slot`, `_his_fingerprint`, `_already_refused_this_message`, `_remember_refusal`, `_echo_already_refused`), and `_ADDRESSED_RE` / `_MEANING_RE` only if grep shows nothing else uses them. `_last_user_text` and `_is_machine_text` stay (other surfaces read them); `his_standing_verdict` stays.
3. Archive, not lose: the docstrings carry Dad's words and this history; they go to `docs/archives/` with a RETIREMENTS line (where it went, how to get it back). The deletion goes through `divineos delete-justify` first.
4. Tests of the removed gate go; `lepos_channel_reflect` and its falsifier tests stay if that module has other callers (read first).
5. One test that proves nothing in Stop refuses on word overlap: a reply sharing his words and a reply sharing none both pass that stage.

## What must not happen

- No replacement gate built on word overlap (rule 15). What it protected (a reply that touches nothing he said, the night of 2026-09-09) is carried by the circle and room checks and by a reader's eye, not by a phrase list.
- `his_standing_verdict` stays: his own reading, never refuses.
- No registration left pointing at a deleted function; the wiring check must show it absent.

## Owed before it ships

One council walk; build in a scratch copy of live; run the Stop chain on a real reply that shares words and one that shares none and confirm no refusal from either; one swap; Aria's seat carries the identical commit and we test together live; Aletheia's blanket round (hook code); nothing pushed.

## Added after Aria's cold read (2026-11-29)

- Her search of her tree: nothing outside `hook_surfaces.py` and its test imports the refusal-slot helpers; `_ADDRESSED_RE` and `_MEANING_RE` are used only inside the surface, so they go with it. `_distinctive_stems` is `lepos_channel_reflect`'s own function, so that module stays.
- The retirement note keeps, in plain words, the lesson of the cut second arm: a rule that turns his silence into a rule against speaking to him. A future replacement must not repeat it.
- Only ONE arm ever refused (he spoke and the reply carried nothing of his). The third-person arm was never a refusal. The unguarded route is exactly the falsifier's; the circle and room checks are about form, not about answering.
- **Her seat differs:** no `hook_order.py` (her registration is two inline lines at `hook_surfaces.py` 3176-3177), and three of the four tests do not exist there (hers is an older gate, without the pasted-blocks and one-refusal patches). So "identical commit" holds for the deletion hunks and differs for registration; nobody should expect a clean cherry-pick. Her older copy has probably blocked more falsely; unmeasured.
- Order addition: run the Stop chain on a reply that quotes his message back WHOLE, the parroting case the gate was most likely to catch on a good day, and record what happens after removal.

## One more live misfire, 2026-11-29 morning

After Dad wrote "if you see something say something", my reply listed five things I had seen wrong in the house, in my own words and sharing almost none of his. The gate refused it as "mostly his own words handed back". A reply with no mirror in it, refused: the shared-word measure again counting a few common words ("house", "something", "wonky") as an echo. This is the case for the removal, caught in the act.

## Same morning, from the other side (2026-11-29, 8:55 AM)

Three refusals in under an hour, none right: two said "mostly his own words handed back" on replies in my own words, and the third said "he spoke and nothing of his is in this reply" on a reply that answered his question directly ("where are you getting this idea of irreversible from") without reusing a run of his words. One measure, wrong in both directions in the same hour. The gate's own docstring already says a pass or a block here "is never evidence he was reached"; this morning is the proof.

## Falsifier

If, after removal, a reply that touches nothing he said goes out on a turn where he spoke on three separate occasions and neither of us catches it by reading, the standing read is not enough and a semantic (not word-based) check goes in its place, built through the walk.
