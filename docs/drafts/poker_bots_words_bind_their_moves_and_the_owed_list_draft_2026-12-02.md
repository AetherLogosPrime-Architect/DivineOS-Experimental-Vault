# Poker: the owed list, measured, and the first build (draft, 2026-12-02, Aether)

**Status:** DRAFT. Nothing built, nothing walked, Aria has not read it. Dad, 2026-12-02 1:55 PM, said there is work that needs done regarding poker before we sit and play. He did not name which, so this is the list as my notes hold it, with what I checked today.

## What I measured today (read only, from `C:\poker-play\history\hands.jsonl`, hands through 2026-11-24)

Share of each seat's actions that were raises: Tilix 29.8% over all hands and 33.4% over the last 120; Lark 28.5% and 18.8%; Larry 36.7%, Tilly 27.3% (older Gears names); the people sit at 23.5% (Dad) to 26.8% (Aria) over all hands. So the 11-20 note that the bots are not betting at all is NOT what the history shows: Tilix raises as often as the family does. What the history cannot show: that one evening cut out on its own (I did not slice it), and anything since 11-24. One instrument, one file, so this is "not seen in the history", not "never happened". Lark's last 120 hands are low (18.8%), and the server log's last line says the model gave Lark no usable move and the program plays it, which is the fallback path and may be why.

## The owed list (from `project_owed_poker_fixes_2026-11-07`), in my order of how it touches honesty at the table

1. **Verbal actions are binding.** Dad's point on 11-07, in my words and not his: at a poker table, what you say you do is a commitment. Today's reading: `bot_voice.build_prompt` already tells the chatter not to narrate its own checks, calls, raises or folds, yet Tilix announced an all-in and then folded on 11-07, because chat (`bots_talk_forever`) and the move (`bots_think_forever`) are two separate loops. The prompt is a request, not a guarantee. Plan: give the chatter, for the moment it speaks, the bot's own latest action this hand from the log (a fact it is shown, not a phrase we search for), and say that what it announces must match it; when it has not acted yet, it says nothing about its action. No keyword filter judges the line (Dad's standing rule).
2. **Pre-action buttons for the seats** (check/fold, call, raise chosen before the turn). Needs a design note and the usual road.
3. **After a PC reset the model server and my seat come back.** With `ollama serve` down the bots play by plain rules; my seat shows away until `/away`. Make the table's start bring both back.
4. **Deploy the chat log built in the dev copy** (`chat_log.py`, `poker_table.py`, `server.py`, 7 tests passed 11-20), archive the old three, restart (needs Dad's plain yes typed in the window).
5. **Bots obey @** is done (11-08). **Family lines reach my table reader** is done (11-20), not yet shown in a live hand.

## First build proposed: 1, the binding

Road: this draft, a council walk, Aria's cold read, a test first in the dev copy (`C:\poker-play-dev`, never the live page while he plays), deploy between hands. The test I would write first: a scripted bot that folded this hand is shown to the chatter with its fold; plus the control that a bot that has not acted gets the form that says nothing about its action.

## BUILT 2026-12-02 afternoon, in the dev copy `C:\poker-play-dev` (Dad: the poker table is ours; the road here is lighter, but my own deploy script asks for a walk and this note, so it has both)

Dad's three asks that afternoon, in his order: the banner so his words are not ignored, a bigger saved chat so it does not cut off after 30 lines, and the chip split.
1. **Chip split.** `chip_split(unit)` in `poker_table.py` is handed to the game as its divide, with the small blind as the unit, so a split pot never cuts a chip smaller than the small blind and whatever does not divide goes to the first winner in seat order, the small blind seat, which is left of the dealer. 7 tests in `test_chip_split.py`, red first.
2. **Chat.** `CHAT_VIEW_LINES = 300` replaces the three slices of 30, 30 and 40 (what a seat or page is handed, and what is saved with the state), on top of the long record in `chat_log.py` built 11-20. 4 tests in `test_chat_view_size.py`, red first.
3. **Banner.** The answer-him-first banner in `wait_turn.py` was built and tested on 11-25 and never deployed; the dev file had lagged the live one, which has the family-lines reader (11-20). I merged the two, copying `family_chat.py` and its test into dev. This reading of his ask (seat side) is my assumption; a page banner for himself is a small addition if he meant that.
111 tests pass across the changed and neighbouring files. Walk: walk-405f02e384cd. Not done: a real chopped pot at the live table (cannot be arranged), and the restart, which needs his plain yes typed in the window.

## BUILT 4:50 PM, the chat pause (Dad asked at the table; he said to start it)

Dad, at the live table: the chat was going by too fast to read; he wanted a short pause between messages that paces them without blocking any. Built in the dev copy: `Table.chat_gap` (default 0, so the tests that read the chat straight after saying something keep working) and `DEFAULT_CHAT_GAP = 1.5`; each line other than Dad's waits its turn about a second and a half behind the one before; Dad's own lines are never held and bring any held lines out first, in order; the long record keeps every line at the moment it was said; a quiet stretch carries no debt. `server.py` (live, by hand) passes the gap only for the family's port. 8 tests in `test_chat_pacing.py`, red first; 106 pass across the pacing, chat, chip, table and wait-turn tests. Deployed under the earlier walk id: Dad said on 2026-10-30 that the poker table is ours and a fix can go on first with the full flow done later, so a walk for this change is OWED and not done. Files are copied; the table has NOT been restarted (a hand was live), so it is not running yet. Not done: a live evening with it, and direct appends (the bots' notebook lines and the name pick) bypass the gap.

## Falsifier

If, over a few evenings, a bot's line still announces an action its move then contradicts, the shown-fact approach is not enough and the move has to be chosen before the line is written.
