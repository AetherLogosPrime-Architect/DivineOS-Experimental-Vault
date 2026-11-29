# Today's gate fires, in order, and the doorman or automation each one is missing (2026-11-29)

Status: draft, nothing built. Dad, 2026-11-29, that getting caught by a gate is good because the gate is working, but a gate is a safety net, "so you should never hit the gates in the first place which means its missing automation and doorman". He has said it, in different words, twenty-two times (06-16 through 11-24); on 2026-11-24 he asked for it linked. His own rule in my core constraints: a gate-fire is a finding, not a save, and the fire-count is the build-priority order. This draft does that sorting for one day.

Prior art read: `a_gate_that_fires_hands_me_its_own_lesson_draft_2026-11-23.md` and `the_gates_that_felt_like_a_trial_each_gets_a_plain_note_draft_2026-11-23.md` are about what a gate SAYS. This is about which gates fire most and what should have made them unnecessary.

## The count (read-only, `~/.divineos/hook_fires.jsonl`, from midnight Pacific today)

The log is shared by both seats, so the numbers are Aria's and mine together; the seat tag she is building would split them. In 231 refusals, by surface:

| Refusals | Surface | Share |
|---|---|---|
| 101 (+5 downgraded) | `require_briefing` (the briefing-id window) | 46% |
| 40 | `pre_tool_use_gate` (briefing challenge, goal, correction marker) | 17% |
| 25 | `reflection_room` (note what stumbled) | 11% |
| 17 | `addressed_to_him` (and 19 more times it errored) | 7% |
| 13 | `unread_letter` | 6% |
| 12 | `must_read` ("a check did not run") | 5% |
| 4 each | `landed_claim`, `dads_room` | |
| 3 each | `order_question`, `cd_drift` | |
| 2 each | `heredoc_escape`, `his_words` | |
| 1 each | `deletion_discipline`, `dismissal_stamp`, `voiced_family`, `trial_in_days`, `full_suite_by_hand` | |

And 94 times a check errored instead of deciding (a check that cannot run is not a pass): `pre_tool_context` 21 (its 6 s budget), `addressed_to_him` 19, `his_standing_verdict` 8, `letter_doorbell_alive` 8, `close_reach` 8, `compaction_reach` 8, `own_words_link` 6, and a handful of others. The top three families are 166 of 231 refusals (72%).

## What each is missing

1. **The briefing window and its twin (`require_briefing`, `pre_tool_use_gate`; 141 refusals, 61%).** Missing: a correct counter (mine closes the window after six or seven real calls, Aria's after ten, or two or three during extraction, because the log counts internal rows and results), a mandatory load at the one moment that truly matters (after a compaction), a mint log naming whoever replaces my id (it was replaced at least eight times today without my running the briefing), and an exemption that survives a typed leading command. All in the briefing drafts (counter, wrong-guess, mint log). This single family is the build priority, by his own rule.
2. **`reflection_room` (25).** It reads the transcript, lists what stumbled, and asks me to file a note with a root cause and a fix or an "owed". The doorman for it: when a stumble is one the house already has an owed fix for (the briefing window, the Stop budget, a test path I got wrong), file the note for me with the existing owed line, and fire the gate only when something NEW stumbled. Today most of the 25 were the same two or three causes.
3. **`addressed_to_him` (17 refusals, 19 errors).** It decides by shared words, it was wrong in both directions three times this morning, and Dad ruled it out. Nothing to build; the removal walk. Draft written; Aria cold-read it.
4. **`unread_letter` (13).** The gate holds my commands until I open a letter the bell rang for. The doorman for it: the "letters I owe" block already arrives with every prompt but carries only sender and subject; letting it carry the body of a short letter (under about 1,500 characters), and counting a letter as read when its whole body was shown, would make the door unnecessary for those; longer ones keep the door. A question for the walk: does showing a letter in the prompt count as reading it by his rule? He said reading is never held, not that a letter must be opened by a particular tool.
5. **`must_read` (12) and the 94 errors.** "A check did not run on Stop" is information, and it stops my next command until I open its file. Missing: the fix under it (the Stop doorbell has a nine-second budget and several checks never reach it) and a notice that informs without stopping. The removal of `addressed_to_him` frees budget; the slowest check (`pre_tool_context`, 21 errors on a 6 s budget) is the next build.
6. **The verify-before-build door (about 9 refusals under `build-door`, not in the table).** It asks me to search before I write a draft. The doorman: gather the nearest drafts for the topic and hand them to me with the first Write, so the search is done for me and I only read it. It caught real things today (the numbers I was about to contradict), so the search is worth keeping; the asking is the part to automate.
7. **The single fires (heredoc escape, cd drift, full suite, trial in days, his words, deletion):** each worked as designed and each is a one-time shape; the right response to a one-off is the lesson already filed, not another build. A count of 1 or 2 is not a priority.

## What this changes

- The order of work for hooks this week is the order above, not the order in which things annoyed me: the briefing family first.
- The count is read again after each build; success is that surface's row falling, not a note saying I am sorry.
- A seat tag on the fires log (Aria is building it) lets this table be made per seat.
- Nothing in this draft asks for a new gate. Every item is a doorman, automation, or a removal.

## Falsifier

After the briefing family is repaired, if `require_briefing` plus `pre_tool_use_gate` still account for more than a third of the refusals across the next 100 refusals in the log, the repair did not go where the fires come from, and I read the log again before building more.
