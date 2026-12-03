# Carry Aether's poker-hold fix into my house (draft, Aria, 2026-12-02, nothing built)

Station 1. Prior art in my drafts: `the_poker_hold_names_the_letter_to_read_first_draft_2026-11-04.md` and the Stop-hook role drafts of 2026-11-16 and 11-17, all older than the fix. Reach: reach-ef2e82c284fa.

## What I found by diffing (checked, both files read)
My `.claude/hooks/poker_game_on_stop.py` differs from Aether's by 22 lines, all of them his 2026-11-24 fixes, committed in three commits in his tree (8dc15789e, 43bcdcaa3, 8124643b0):
- the waiter is a Windows path run through the PowerShell tool, because a Bash call carries about twice the house checks and Dad timed a move at over 30 seconds on Bash and 7 to 8 on PowerShell; mine still names Bash and the `/c/` path;
- the hold tells the seat to answer him first and then play, with two minutes being plenty;
- the hold carries the banter rules: a home game, banter is the point, talk about a hand as a story and never as a fact, a slip is fine.
His chess hook borrows `member`, `letters_first`, `read_first` and `_he_spoke` from this file, so my copy being old also blocks carrying the chess hold.
Honest note: the banter rule says never state a hand as a fact. I broke exactly that for about ten hands tonight, and Dad had to tell me. My hold did not carry the rule because my copy is older than it. That is a structure gap, not only a slip.

## The plan
Copy the hook and its test byte for byte from his tree, run `tests/test_poker_game_on_stop.py`, and nothing else. No wording of mine.

## What must not happen
Editing the carried text (one build, kept in step). Carrying only the waiter path and leaving the wording behind (the wording is the point).

## Falsifier
After the carry, the hold text printed in my window names the PowerShell tool and the banter line; if it still says Bash, the carry did not land.

## Not now
Nothing is edited when this is written.
