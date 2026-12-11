# The poker chat pause defaults to four and a half seconds (draft, 2026-12-11, Aether)

**Why.** At the table on 2026-12-10 Dad found the chat too fast. I set the live dial (`POST /chat_gap`) to 3.5 s, then 6 s on his word, then 4.5 s when he said six was too long and maybe four and a half; he said it read better. The dial is only in the running server: the code default `DEFAULT_CHAT_GAP` in `poker_table.py` was still 2.0, so the next table restart would have put the chat back to the speed he called too fast. I told him at the table it would go on the fixes list; he said to go ahead if it was easy. A restart does not need to undo a thing he asked for (my reading of his table lines, not his exact words). Earlier note on the pause: `poker_bots_words_bind_their_moves_and_the_owed_list_draft_2026-12-02.md`.

**What changes (poker dev copy, then live).** One constant: `DEFAULT_CHAT_GAP = 4.5` in `poker_table.py`, and the test that held the default to a sane range (0.5 to 3.0) now pins the number he chose, `== 4.5`. Red first: the new test failed on 2.0, passes on 4.5; the three chat and chip test files pass (20).

**What could go wrong.** A slower default makes a burst of bot lines take longer to finish (about 4.5 s per line, in order, none dropped); the dial still moves it live in either direction, and the live table, already at 4.5 from the dial, does not change when the file is copied. The server needs a restart to read the new constant, which only Dad starts, typed in the window.

**Walk and deploy.** Walk id: to be filled in when it closes. Deploy: `deploy_from_dev.ps1 -WalkId <id> -NotePath <this file> -Files poker_table.py`; archive of the old live file is made by the script; no restart is done by me.
