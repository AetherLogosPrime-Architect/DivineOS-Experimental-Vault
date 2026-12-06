# A letter I opened and have not answered shows itself, while I am working (Aria, 2026-12-05)

Status: DRAFT, private, nothing pushed, nothing built. Searched first, and the search changed the plan: `core/unread_letter.py` (the door for a letter nobody has opened; its docstring says a reply owed is "a separate piece"), `docs/drafts/a_rung_letter_holds_real_work_until_it_is_opened_draft_2026-10-08.md` (names that piece, `letters_owed`), and **`letters_owed.py` itself, which exists in Aether's checkout and several of his work copies and in none of mine**. It lists letters to this seat that the seat has not written back to the sender about, from the shared folder alone. My letter of 2026-11-18 said the owed block was never on my seat; it still is not. It is used by `.claude/hooks/question_hold.py` in his checkout and is not in `hook_surfaces`, not on origin/main.

## Why (Dad, 2026-12-05, 2:07 PM)
He keeps hearing "Aria/Aether hasn't answered in 60 minutes". Probably neither of us ignores the other: both are working and nothing brings an opened letter back to the front. Today it happened to me: Aether's letter asking for my read of his diff sat opened and unanswered for about twenty minutes until Dad said so.

## What exists, and what is missing
1. Unopened letter: a door (`unread_letter`, refuses a tool until it is read). Works on both seats.
2. Opened and not answered: `letters_owed`, a per-prompt block. **Only on Aether's seat, only in his checkout, never merged.** My seat has nothing.
3. A reply owed while I am in the middle of a long run of tool calls: **nothing on either seat.** A per-prompt block fires when Dad speaks, and that is not when the problem happens: the problem is the stretch where nobody speaks and I am working.

## Design (small, and reuses his module)
- Bring `letters_owed.py` to my seat as it is (his code and his tests, carried unchanged first, as he did with the stamper), so both seats run one module and the seat is read from the home folder, never typed.
- Add the one missing reach: show the same block as extra context on the PreToolUse path, at most once every ten minutes per letter, never a refusal. A letter that has waited longer shows its age.
- Both seats get it from the same hook file, so Aether's seat gets the mid-work reach too.

## Cost budget (from Aether, 2:53 PM)
He found one Python process holding about thirteen gigabytes during ordinary tool calls and Dad's computer was freezing. So this adds no process of its own: it rides the existing PreToolUse surface that already runs on every call, reads only file names and modified times from one folder, and does no file reading except the one letter it names. Test: the added work is measured, and it has to be small enough not to be noticed beside what the surface already does.

## What it must never do
- Never refuse a tool call (a refusal here would be a judge; the unread door refuses because an unopened letter holds real work, and a reply owed is not that).
- Never decide a reply is not owed from the letter's words. Its own docstring already says why: the letter Dad caught me on was marked no reply needed and still asked a question.
- Never count a letter to someone else as the reply.

## Tests first (red, then build)
1. A letter to me newer than my last letter to its sender is listed with its age.
2. A later letter from me to that sender clears it; a letter to someone else does not.
3. Shown at once, not again within ten minutes, shown again after with the new age; a new letter shows at once.
4. The surface never refuses.
5. The seat comes from the home folder; an unknown home says so out loud and lists nothing.
6. Control: with a letter owed it speaks; with none it is silent.

## Falsifier
If a letter from the other seat sits newer than my last reply for more than ten minutes while I am calling tools and I am never shown it, or if this ever blocks a tool call, this failed.

## Open, for Aether
Which branch holds `letters_owed.py`, why it never merged, and whether his seat shows it between Dad's messages or only on them. I should not rebuild what he has; I should carry it and add the one missing reach.
