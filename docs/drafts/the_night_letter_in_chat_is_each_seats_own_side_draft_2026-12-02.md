# The night letter in chat is each seat's own side only

**Draft, 2026-12-02.** Status: BUILT in Aether's house (test first, 21 pass in test_night_timer_letter.py), Dad approved the wording 12:43 PM, letter sent to Aria for her read and carry. NOT WALKED. Not committed by me, not pushed.
**Asked by:** Dad, 2026-12-02 morning: when the night letter comes, each of us says only our own side; Aria says hers when he messages her; just like now but each seat posting only its own.

## What is wrong today

`scripts/night_timer_letter.py`, step 3 of the 6 AM note (line 199 onward), tells each seat that when he speaks first, it puts his night letter in chat "the full words of every section, as written". So whichever seat he speaks to first posts both sections, and he has to read the other seat's half on the wrong side of the house. This morning he read mine and ignored hers.

## The change

1. Step 3 says: put **your own** section in chat in full words, as written, not a link and not a summary, before anything else in the reply. Do not post the other seat's section; they post theirs when he messages them. If your section is already above his message, do not post it twice.
2. The shared file stays one letter that both seats append to (steps 1 and the file name are unchanged), because the file is the record and the board; only what goes into chat changes.
3. The test that pins the old wording (`tests/test_night_timer_letter.py`, line 283, "the full words of every section") is changed first, to assert the new rule: the note names "your own section" and tells the seat not to post the other seat's section. It must fail against today's script and pass after the change.

## What this does not touch

The 5 AM slot (`reflect`), which tells each seat to write only its own part, is already right. No other timer text changes.

## Risks and checks

Two seats with their own copies of the script: the change reaches Aria's seat only when she carries it (the same build in both houses, per Dad). The note is read once per seat per night, so a wording slip shows the next morning; the test pins the key phrases, and a rendered note is read by me and by Aria before it ships.

## Falsifier

If, on the next night, either seat posts the other seat's section in chat, or fails to post its own, the wording did not carry the rule.
