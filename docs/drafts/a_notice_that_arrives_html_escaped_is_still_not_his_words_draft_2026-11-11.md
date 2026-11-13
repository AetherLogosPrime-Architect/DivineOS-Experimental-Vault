# The mirror gate has a second, older reader of "his message" that hears the compaction notice as him (draft, 2026-11-11, Aether)

(The file name still says "html escaped" because that was my first diagnosis. It was wrong, and this page says so below instead of being renamed in the dark.)

**Status:** step 1 of the build flow. Nothing is built from this page. Found by Dad's 8:17 PM words: *"the routing around any gate is what bothers me.. as it means it needs fixed not avoided"*. Related earlier drafts read first: `the_harness_wrapper_around_his_midturn_message_is_not_his_words_draft_2026-11-01.md` and `one_list_of_the_notices_that_open_a_turn_draft_2026-10-27.md`.

## The failure

Tonight the mirror gate (`addressed_to_him`) blocked a reply of mine because it was "mostly his own words handed back", printing as his message the whole compaction context block. That was not his message; it was the harness's continuation notice. I called it a false alarm and moved on.

## My first diagnosis was wrong (found by walking into it, 2026-11-11 8:40 PM)

I read the printed `&lt;system-reminder>` and concluded the notice arrived HTML-escaped and the reader only knew the literal tag. I wrote a whole draft on that. Before building I measured it. Across 89 transcripts and 32,671 of his text records, zero start with an escaped tag, while 5,769 start with a literal one (so the instrument can find a case; the control was alive). The escaping is only how the gate's refusal was shown to me.

## The real cause, reproduced with the real record

There are two readers of "what he said". `his_message.hear()` is the house's one reader, and given the real compaction record from tonight it returns nothing (correct: not his). `_last_user_text` in `hook_surfaces.py` has its own older test, `_is_machine_text`, and given the same real records it returns False for all four compaction records in this session: two begin with `This session is being continued from a previous conversation`, two begin with `<system-reminder>` blocks followed by that line. So the mirror gate takes the whole block as his latest message. Two readers, and the older one is the one the gate uses.

## Proposed shape (undecided, to be walked)

`_last_user_text` stops keeping its own list and asks the one reader (`his_message`) whether a record is his. If `his_message` already classifies the compaction record as not his (verified above), the second list is deleted rather than extended: one reader, which is what the 2026-10-27 draft already wanted. Where `his_message.hear()` is not the right shape for what `_last_user_text` returns (it returns text, with a stamp for scheduled wakes), a thin adapter calls it.

**What it must not do:** drop a real message of his. The real-world control: every one of his saved messages (32,671 records) must still come back as his, and all four compaction records must come back as not his. Tests replay those real records, not a synthetic one.

## Success and falsifier

Success: replay of this session's four compaction records gives nothing; replay of a sample of his real messages gives them unchanged. Falsified if any real message of his is dropped, or if the gate still prints the context block as his words.

## Files

`src/divineos/core/hook_surfaces.py` (`_last_user_text`, `_is_machine_text`), possibly `src/divineos/core/his_message.py` for the adapter, and tests that replay real records. Next: finish the design walk (opened as walk-cc28ffd68b62, all eight templates read), then build and replay through the real doorbell.

## What the design walk changed (walk-cc28ffd68b62, 8 lenses, normal; every full template read first)

1. The second hand-kept list is deleted, not extended; the one reader decides (Hoare, Schneier).
2. Test fixtures are the real compaction records and a sample of his real messages (Yudkowsky, Shannon).
3. The refusal gains a plain line saying what to do if the quoted text is not his typing (Norman).
4. The first diagnosis was dropped after measuring (Wittgenstein, Polya).
5. Matching is by position and structure, never by a phrase contained anywhere (Knuth).

Note: the walk's scope listed `his_message.py` and this page; the build also touches `hook_surfaces.py`, which the scope did not name. The finished-bundle walk covers it.
