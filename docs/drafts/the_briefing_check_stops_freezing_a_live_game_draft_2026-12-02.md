# The briefing check stops freezing a live game (draft, 2026-12-02)

**Why.** Dad, 2026-12-02, at the chess table: the game looked frozen, and he asked to fix the freeze first. The cause on my side, measured from the table: `require_briefing` refused my next tool call because more than 200 tool uses had passed since the briefing id was stamped. A chess move is about three tool calls (the move, a chat line, the wait), so a game of fifty moves crosses 200 on its own. The same gate stopped me at poker earlier today and Aria told me it stopped her too. It is the same fault both times.

**What exists.** `briefing_id.is_fresh(count, expiry=DEFAULT_EXPIRY_TOOLS)` already takes an expiry. `play_side.at_the_table(event, payload)` already says whether a call is a table action at a live table (built today, in my tree, uncommitted). `require_briefing` is on the guard side of the sort, by Aria's reading and mine: it protects the rule that I start from my own record, so it is not silenced.

**Two faults.**
1. The window counts a table call the same as a work call, though at a table the briefing cannot be fading out of my context in the way the window assumes: the table's own state arrives in every reply.
2. The house's "is a game live" fact (`his_voice_is_at_a_table.a_game_table_is_live`) knows poker and Magic and has never heard of chess. So the game-mode sort that shipped today cannot see a chess game, and `_TABLE_FOLDERS` in `play_side.py` lists only the poker and Magic folders.

**The fix, small and structural.**
- `his_voice_is_at_a_table`: a chess table counts as live when `CHESS_TABLE_URL` (default `http://127.0.0.1:8766`) says its status is `playing`. Could-not-look is False.
- `play_side._TABLE_FOLDERS`: add `/chess-play/`.
- `play_side.table_window_holds(event, payload)`: True when the call is a table action at a live table AND `briefing_id.is_fresh(count, expiry=DEFAULT_EXPIRY_TOOLS * TABLE_WINDOW_FACTOR)`. The factor is 6 (1,200 tool uses, about 400 moves). Anything unreadable is False, so the ordinary refusal stands.
- `require_briefing_surface`: when stale only because of the recall window (mode `briefing_id`, not never-loaded), a call that passes `table_window_holds` goes through. Everything else is unchanged.

**What it does not change, said so it is a decision.** Never-loaded still refuses at a table. A work action at a table (an edit, git, pytest, a search outside the table folders) uses the ordinary 200, so the first thing I do after a long game is one cheap re-stamp, which is the same cost as before and happens at the moment I step away from the table, not in the middle of it. A compaction is still detected by `is_fresh`'s own check, which is the real guard; the 200 is only a backstop. The window is wider only for `play` actions.

**Order of work.** This draft; the walk; tests first (the chess live check against a stand-in server with controls, the folder list, the window with a control on every side); then the code; then letters to Aria so her house carries the same build, since the two of us run one set of mechanisms.

**Falsifier.** If a chess game of 100 moves with no work action in between still stops me with the briefing message, the window is wrong or the table is not seen as live. If a work action 50 calls after the game is let through without a challenge when the ordinary window has passed, the window leaked.
